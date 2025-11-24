"""3-stage LLM Council orchestration."""

from typing import List, Dict, Any, Tuple
from .openrouter import query_models_parallel, query_model
from .config import COUNCIL_MODELS, CHAIRMAN_MODEL, TAVILY_API_KEY, SUMMARY_MODEL, TOKEN_LIMIT_FOR_SUMMARY
import json
import re


async def summarize_text(text: str) -> str:
    """
    Summarize text if it exceeds the token limit.
    Using a simple heuristic of 4 chars per token for estimation.
    """
    if len(text) / 4 <= TOKEN_LIMIT_FOR_SUMMARY:
        return text

    prompt = f"""Summarize the following text into 2 sentences maximum. Capture the core argument and key details.

Text:
{text}

Summary:"""

    messages = [{"role": "user", "content": prompt}]
    
    # Use the summary model
    response = await query_model(SUMMARY_MODEL, messages)
    
    if response and response.get('content'):
        return response.get('content')
    
    return text  # Fallback to original if summarization fails


async def stage0_research(user_query: str) -> str:
    """
    Stage 0: Research the topic using Tavily API.
    
    Args:
        user_query: The user's question
        
    Returns:
        String containing search context or empty string if failed/no key
    """
    if not TAVILY_API_KEY:
        return ""
        
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=TAVILY_API_KEY)
        
        # Search for context
        response = client.search(
            query=user_query,
            search_depth="advanced",
            max_results=5
        )
        
        results = response.get("results", [])
        if not results:
            return ""
            
        # Format context
        context_parts = []
        for result in results:
            context_parts.append(f"Source: {result['title']}\nURL: {result['url']}\nContent: {result['content']}")
            
        return "\n\n".join(context_parts)
        
    except Exception as e:
        print(f"Stage 0 research failed: {e}")
        return ""


async def stage1_collect_responses(user_query: str, context: str = "") -> List[Dict[str, Any]]:
    """
    Stage 1: Collect individual responses from all council models.

    Args:
        user_query: The user's question
        context: Optional research context from Stage 0

    Returns:
        List of dicts with 'model' and 'response' keys
    """
    if context:
        prompt = f"""Context information is below.
---------------------
{context}
---------------------

Given the context information and not prior knowledge, answer the query.

Query: {user_query}"""
    else:
        prompt = user_query

    messages = [{"role": "user", "content": prompt}]

    # Query all models in parallel
    responses = await query_models_parallel(COUNCIL_MODELS, messages)

    # Format results
    stage1_results = []
    for model, response in responses.items():
        if response is not None:  # Only include successful responses
            stage1_results.append({
                "model": model,
                "response": response.get('content', '')
            })

    return stage1_results


async def stage2_collect_rankings(
    user_query: str,
    stage1_results: List[Dict[str, Any]]
) -> Tuple[List[Dict[str, Any]], Dict[str, str]]:
    """
    Stage 2: Each model ranks the anonymized responses using strict JSON format.
    Implements Rule 1 (Summarization) and Rule 5 (JSON efficiency).

    Args:
        user_query: The original user query
        stage1_results: Results from Stage 1

    Returns:
        Tuple of (rankings list, label_to_model mapping)
    """
    # Create anonymized labels for responses (Response A, Response B, etc.)
    labels = [chr(65 + i) for i in range(len(stage1_results))]  # A, B, C, ...

    # Create mapping from label to model name
    label_to_model = {
        f"Response {label}": result['model']
        for label, result in zip(labels, stage1_results)
    }

    # Prepare responses text (with summarization if needed)
    responses_text_parts = []
    for label, result in zip(labels, stage1_results):
        original_text = result['response']
        # Summarize if too long (Rule 1)
        processed_text = await summarize_text(original_text)
        responses_text_parts.append(f"--- {label} ---\n{processed_text}")

    responses_text = "\n\n".join(responses_text_parts)

    ranking_prompt = f"""Query: {user_query}

Responses (labeled A-{labels[-1]}):
{responses_text}

You are a ruthless efficiency judge. Rank strictly by accuracy, clarity, and depth of insight.

Reply with ONLY a single valid JSON object and nothing else:

{{
  "best": "C",
  "score": 9,
  "why_best": "Single strongest advantage in ≤ 18 words.",
  "worst": "A",
  "why_worst": "Single biggest flaw in ≤ 14 words."
}}

Do not lecture, do not explain further, do not add any other text."""

    messages = [{"role": "user", "content": ranking_prompt}]

    # Get rankings from all council models in parallel
    # Note: Ideally we'd use response_format={"type": "json_object"} if supported by all providers
    responses = await query_models_parallel(COUNCIL_MODELS, messages)

    # Format results
    stage2_results = []
    for model, response in responses.items():
        if response is not None:
            full_text = response.get('content', '')
            parsed_json = extract_json_from_text(full_text)
            
            stage2_results.append({
                "model": model,
                "ranking": full_text, # Keep raw text for debug
                "parsed_ranking": parsed_json
            })

    return stage2_results, label_to_model


async def stage3_synthesize_final(
    user_query: str,
    stage1_results: List[Dict[str, Any]],
    stage2_results: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Stage 3: Chairman synthesizes final response using compact JSON critiques.

    Args:
        user_query: The original user query
        stage1_results: Individual model responses from Stage 1
        stage2_results: Rankings from Stage 2

    Returns:
        Dict with 'model' and 'response' keys
    """
    # Build comprehensive context for chairman
    # Keep full originals for context as per instructions
    stage1_text = "\n\n".join([
        f"--- {chr(65+i)} --- {result['response']}"
        for i, result in enumerate(stage1_results)
    ])

    # Extract just the JSON objects for the prompt
    reviewer_jsons = [r['parsed_ranking'] for r in stage2_results if r['parsed_ranking']]
    
    chairman_prompt = f"""Original user query:
{user_query}

All candidate responses (keep full originals for context):
{stage1_text}

Compact peer judgments (JSON array):
{json.dumps(reviewer_jsons, ensure_ascii=False)}

Your job: Synthesize the single best possible answer. 
- Heavily favor content from responses that received the most "best" votes and highest scores.
- Fix any errors or weaknesses noted in the judgments.
- Output ONLY the final answer, no metadata, no "here is the synthesis", no voting summary."""

    messages = [{"role": "user", "content": chairman_prompt}]

    # Query the chairman model
    response = await query_model(CHAIRMAN_MODEL, messages)

    if response is None:
        # Fallback if chairman fails
        return {
            "model": CHAIRMAN_MODEL,
            "response": "Error: Unable to generate final synthesis."
        }

    return {
        "model": CHAIRMAN_MODEL,
        "response": response.get('content', '')
    }


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    Robustly extract JSON object from text.
    Handles markdown code blocks and raw JSON.
    """
    try:
        # Try parsing directly
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try finding JSON block
    try:
        # Look for ```json ... ``` or just { ... }
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
        
    return {} # Return empty dict if parsing fails


def calculate_aggregate_rankings(
    stage2_results: List[Dict[str, Any]],
    label_to_model: Dict[str, str]
) -> List[Dict[str, Any]]:
    """
    Calculate aggregate rankings based on "best" votes and scores.
    """
    from collections import defaultdict

    # Track scores and votes
    model_stats = defaultdict(lambda: {"score_sum": 0, "count": 0, "best_votes": 0, "worst_votes": 0})
    
    # Reverse mapping to find model name from label (A, B, C...)
    # label_to_model is "Response A": "model_name"
    # We need to map "A" -> "model_name"
    label_char_to_model = {}
    for label_str, model_name in label_to_model.items():
        # label_str is "Response A"
        char = label_str.split()[-1]
        label_char_to_model[char] = model_name

    for result in stage2_results:
        ranking = result.get('parsed_ranking', {})
        if not ranking:
            continue
            
        # Process "best" vote
        best_label = ranking.get('best')
        if best_label and best_label in label_char_to_model:
            model = label_char_to_model[best_label]
            model_stats[model]['best_votes'] += 1
            
            # Add score to the best model
            score = ranking.get('score', 0)
            if isinstance(score, (int, float)):
                model_stats[model]['score_sum'] += score
                model_stats[model]['count'] += 1

        # Process "worst" vote
        worst_label = ranking.get('worst')
        if worst_label and worst_label in label_char_to_model:
            model = label_char_to_model[worst_label]
            model_stats[model]['worst_votes'] += 1

    # Calculate averages
    aggregate = []
    for model, stats in model_stats.items():
        avg_score = stats['score_sum'] / stats['count'] if stats['count'] > 0 else 0
        aggregate.append({
            "model": model,
            "average_score": round(avg_score, 1),
            "best_votes": stats['best_votes'],
            "worst_votes": stats['worst_votes']
        })

    # Sort by best votes (descending), then average score (descending)
    aggregate.sort(key=lambda x: (x['best_votes'], x['average_score']), reverse=True)

    return aggregate


async def generate_conversation_title(user_query: str) -> str:
    """
    Generate a short title for a conversation based on the first user message.

    Args:
        user_query: The first user message

    Returns:
        A short title (3-5 words)
    """
    title_prompt = f"""Generate a very short title (3-5 words maximum) that summarizes the following question.
The title should be concise and descriptive. Do not use quotes or punctuation in the title.

Question: {user_query}

Title:"""

    messages = [{"role": "user", "content": title_prompt}]

    # Use gemini-2.5-flash for title generation (fast and cheap)
    response = await query_model("google/gemini-2.5-flash", messages, timeout=30.0)

    if response is None:
        # Fallback to a generic title
        return "New Conversation"

    title = response.get('content', 'New Conversation').strip()

    # Clean up the title - remove quotes, limit length
    title = title.strip('"\'')

    # Truncate if too long
    if len(title) > 50:
        title = title[:47] + "..."

    return title


async def run_full_council(user_query: str) -> Tuple[List, List, Dict, Dict]:
    """
    Run the complete 3-stage council process.

    Args:
        user_query: The user's question

    Returns:
        Tuple of (stage1_results, stage2_results, stage3_result, metadata)
    """
    # Stage 0: Research
    context = await stage0_research(user_query)

    # Stage 1: Collect individual responses
    stage1_results = await stage1_collect_responses(user_query, context)

    # If no models responded successfully, return error
    if not stage1_results:
        return [], [], {
            "model": "error",
            "response": "All models failed to respond. Please try again."
        }, {}

    # Stage 2: Collect rankings
    stage2_results, label_to_model = await stage2_collect_rankings(user_query, stage1_results)

    # Calculate aggregate rankings
    aggregate_rankings = calculate_aggregate_rankings(stage2_results, label_to_model)

    # Stage 3: Synthesize final answer
    stage3_result = await stage3_synthesize_final(
        user_query,
        stage1_results,
        stage2_results
    )

    # Prepare metadata
    metadata = {
        "label_to_model": label_to_model,
        "aggregate_rankings": aggregate_rankings,
        "research_context": context  # Include context in metadata
    }

    return stage1_results, stage2_results, stage3_result, metadata
