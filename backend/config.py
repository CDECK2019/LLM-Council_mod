"""Configuration for the LLM Council."""

import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter API key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Tavily API key for Stage 0 Research
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Council members - list of OpenRouter model identifiers
COUNCIL_MODELS = [
    "openai/gpt-5.1",
    "anthropic/claude-sonnet-4.5",
    "google/gemini-2.5-flash",
]
# Chairman model - synthesizes final response
CHAIRMAN_MODEL = "x-ai/grok-4"

# Summary model for long responses (Rule 1)
SUMMARY_MODEL = "meta-llama/llama-3.1-70b-instruct"
TOKEN_LIMIT_FOR_SUMMARY = 350

# OpenRouter API endpoint
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Data directory for conversation storage
DATA_DIR = "data/conversations"
