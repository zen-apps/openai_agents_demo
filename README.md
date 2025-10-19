# OpenAI Agents Demo

## Demo Recording

![Demo](openai_agents_demo.gif)

## Overview

This project demonstrates the [OpenAI Agents Framework](https://github.com/openai/openai-agents-python), showcasing how to build AI agents with:
- Function calling (tools)
- Structured outputs with Pydantic models
- Multi-agent collaboration
- Non-OpenAI LLM integration (Mistral via LiteLLM) - using Mistral is optional

## Features

The demo includes three FastAPI endpoints that demonstrate different agent capabilities:

### 1. `/openai_weather_demo` - Basic Agent with Tools
A simple weather agent powered by GPT-4o-mini that:
- Uses a custom `get_weather` tool to fetch weather data
- Returns structured output (city, temperature, clothing recommendations)
- Demonstrates basic function calling

**Example:**
```
GET /openai_weather_demo?city=San Francisco
```

### 2. `/mistral_weather_demo` - Multi-Model Support
The same weather agent, but using Mistral's model instead of OpenAI:
- Shows how to integrate non-OpenAI models via LiteLLM
- Uses the same tools and structured outputs
- Demonstrates model flexibility in the agents framework

**Example:**
```
GET /mistral_weather_demo?city=Boston
```

### 3. `/hello_llm_agents_evaluator` - Multi-Agent System
A sophisticated multi-agent workflow that searches for sports news:
- **FanAgent**: Searches the web for sports team news using Tavily
- **EvaluatorAgent**: Scores articles based on sentiment (1-10)
- Iterative improvement: If the score doesn't meet the target, FanAgent searches again with feedback
- Domain deduplication to avoid repeat sources
- Configurable sentiment targets (positive/negative news)

**Example:**
```
GET /hello_llm_agents_evaluator?sports_team=Minnesota Vikings&desired_positive_sentiment=true
```

## Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd openai_agents_demo
```

2. **Set up environment variables**
```bash
cp .env.sample .env
```

Edit `.env` and add your API keys:
- `OPENAI_API_KEY` - From [OpenAI](https://platform.openai.com/)
- `TAVILY_API_KEY` - From [Tavily](https://tavily.com/)
- `MISTRAL_API_KEY` - From [Mistral AI](https://mistral.ai/) - using Mistral is optional

3. **Install dependencies with uv**
```bash
uv sync
```

4. **Run the application**
```bash
uv run python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Technologies Used

- **OpenAI Agents Framework**: Multi-agent orchestration
- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation and structured outputs
- **Tavily**: Web search API
- **LiteLLM**: Unified interface for multiple LLM providers
- **uv**: Fast Python package installer and resolver

## Learn More

- [OpenAI Agents Documentation](https://github.com/openai/openai-agents-python)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Tavily API](https://docs.tavily.com/)

## License

MIT
