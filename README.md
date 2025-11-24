# LLM Council

![llmcouncil](header.jpg)

> **"Know thyself"** - Ancient wisdom meets modern AI

The idea of this repo is that instead of asking a question to your favorite LLM provider (e.g. OpenAI GPT 5.1, Google Gemini 3.0 Pro, Anthropic Claude Sonnet 4.5, xAI Grok 4, etc.), you can group them into your "LLM Council". This repo is a simple, local web app that essentially looks like ChatGPT except it uses OpenRouter to send your query to multiple LLMs, it then asks them to review and rank each other's work, and finally a Chairman LLM produces the final response.

In a bit more detail, here is what happens when you submit a query:

1. **Stage 1: First opinions**. The user query is given to all LLMs individually, and the responses are collected. The individual responses are shown in a "tab view", so that the user can inspect them all one by one.
2. **Stage 2: Review**. Each individual LLM is given the responses of the other LLMs. Under the hood, the LLM identities are anonymized so that the LLM can't play favorites when judging their outputs. The LLM is asked to rank them in accuracy and insight.
3. **Stage 3: Final response**. The designated Chairman of the LLM Council takes all of the model's responses and compiles them into a single final answer that is presented to the user.

## ✨ UI Enhancements

The application now features a premium, mystical interface inspired by ancient wisdom:

- **🌌 Ethereal Background**: Animated cosmic background with floating particles and shimmering light rays
- **🪟 Glassmorphism**: Premium glass-like cards with backdrop blur effects
- **✨ Smooth Animations**: Real-time stage indicators with micro-interactions
- **🎭 Ancient Wisdom**: "Know thyself" - a reminder of Delphi's timeless counsel
- **💬 Real-time Streaming**: Watch all three stages unfold as they happen using Server-Sent Events

## Vibe Code Alert

This project was 99% vibe coded as a fun Saturday hack because I wanted to explore and evaluate a number of LLMs side by side in the process of [reading books together with LLMs](https://x.com/karpathy/status/1990577951671509438). It's nice and useful to see multiple responses side by side, and also the cross-opinions of all LLMs on each other's outputs. I'm not going to support it in any way, it's provided here as is for other people's inspiration and I don't intend to improve it. Code is ephemeral now and libraries are over, ask your LLM to change it in whatever way you like.

## Setup

### 1. Install Dependencies

The project uses [uv](https://docs.astral.sh/uv/) for project management.

**Backend:**
```bash
uv sync
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### 2. Configure API Key

Create a `.env` file in the project root:

```bash
OPENROUTER_API_KEY=sk-or-v1-...
```

Get your API key at [openrouter.ai](https://openrouter.ai/). Make sure to purchase the credits you need, or sign up for automatic top up.

### 3. Configure Models (Optional)

Edit `backend/config.py` to customize the council:

```python
COUNCIL_MODELS = [
    "openai/gpt-5.1",
    "google/gemini-3-pro-preview",
    "anthropic/claude-sonnet-4.5",
    "x-ai/grok-4",
]

CHAIRMAN_MODEL = "google/gemini-3-pro-preview"
```

You can use any models available on [OpenRouter](https://openrouter.ai/models).

## Running the Application

**Option 1: Use the start script**
```bash
./start.sh
```

**Option 2: Run manually**

Terminal 1 (Backend):
```bash
uv run python -m backend.main
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

Then open **http://localhost:5174** in your browser (or http://localhost:5173 if that port is used).

## Tech Stack

- **Backend:** FastAPI (Python 3.10+), async httpx, OpenRouter API, Server-Sent Events for streaming
- **Frontend:** React 18 + Vite, react-markdown for rendering, glassmorphic UI design
- **Storage:** JSON files in `data/conversations/`
- **Package Management:** uv for Python, npm for JavaScript

## Project Structure

```
llm-council/
├── backend/
│   ├── main.py              # FastAPI application & streaming endpoints
│   ├── config.py            # Configuration & model selection
│   ├── council.py           # Three-stage council logic
│   └── storage.py           # JSON-based conversation storage
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Stage1.jsx   # Individual responses view
│   │   │   ├── Stage2.jsx   # Peer review view
│   │   │   └── Stage3.jsx   # Final answer view
│   │   ├── App.jsx
│   │   ├── api.js           # API client with SSE support
│   │   └── index.css        # Glassmorphic design system
│   └── package.json
├── data/
│   └── conversations/       # Stored conversations (gitignored)
├── .env                     # Environment variables (gitignored)
└── README.md
```

## Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError`  
**Solution**: Run `uv sync` to install all dependencies

**Problem**: Port 8001 already in use  
**Solution**: Kill existing process: `lsof -ti:8001 | xargs kill`

### Frontend Issues

**Problem**: Port conflict  
**Solution**: Vite will automatically use the next available port (5173, 5174, etc.)

### API Issues

**Problem**: 401 Unauthorized errors from OpenRouter  
**Solution**: Verify your `.env` file has a valid `OPENROUTER_API_KEY`

**Problem**: CORS errors in browser console  
**Solution**: 
1. Ensure backend is running on port 8001
2. Check that your frontend port (5173 or 5174) is in the `allow_origins` list in `backend/main.py`

**Problem**: No responses appearing  
**Solution**:
1. Check backend terminal for error messages
2. Verify OpenRouter API key is valid and has credits
3. Make sure you've created a "New Conversation" before sending messages

## How to Use

1. **Start both servers** (backend and frontend)
2. **Open browser** to http://localhost:5174
3. **Click the menu** (☰) and select "New Conversation"
4. **Type your question** and press Enter
5. **Watch the council deliberate** through all three stages in real-time:
   - Stage 1: Individual LLM responses (switch between tabs)
   - Stage 2: Peer reviews and rankings
   - Stage 3: Final synthesized answer

**Pro tip**: Use Shift+Enter for multi-line questions, Enter to send.

## Use Cases

Perfect for:
- **Research questions** requiring multiple perspectives
- **Critical analysis** benefiting from peer review
- **Complex problems** where different AI models excel at different aspects
- **Learning** by seeing how different models approach the same question
- **Decision making** leveraging collective AI intelligence

## License

[Your license here]

---

<div align="center">

**🏛️ LLM Council - Where AI Minds Meet 🏛️**

*Built with wisdom, powered by collective intelligence*

</div>
