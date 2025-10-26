# research-agent

A multi-agent system specialized for **Hong Kong Stock Market Research**, built with Google's Agent Development Kit (ADK) and integrated with AIO Sandbox MCP tools.

Agent generated with [`googleCloudPlatform/agent-starter-pack`](https://github.com/GoogleCloudPlatform/agent-starter-pack) version `0.17.5`

## Overview

This project implements a sophisticated multi-agent system for comprehensive Hong Kong stock market analysis. The system consists of 6 specialized agents that work together to provide:

- **Real-time market data** from HKEX, Yahoo Finance HK, and AAStocks
- **News sentiment analysis** from SCMP, Bloomberg HK, and Reuters
- **Financial report analysis** with ratio calculations and earnings insights
- **Regulatory monitoring** of HKEX announcements and SFC filings
- **Technical analysis** with chart patterns and trading signals
- **Intelligent orchestration** that coordinates all agents and synthesizes insights

### Multi-Agent Architecture (ADK Pattern)

This system uses Google ADK's official multi-agent pattern with a root agent that coordinates sub-agents.

```
┌──────────────────────────────────────────────────────────────┐
│          hk_stock_research_agent (Root Agent)                │
│                 (Gemini 2.5 Pro)                             │
│                                                              │
│  • Receives all user queries                                 │
│  • Delegates to sub-agents using transfer_to_agent()        │
│  • Synthesizes results from context.state                    │
│  • Generates comprehensive reports                           │
│                                                              │
│  sub_agents = [                                              │
│    market_data_agent,        ─────┐                         │
│    news_sentiment_agent,     ─────┤                         │
│    financial_report_agent,   ─────┼─────────┐               │
│    regulatory_agent,         ─────┤         │               │
│    technical_analysis_agent  ─────┘         │               │
│  ]                                           │               │
└──────────────────────────────────────────────┼───────────────┘
                                               │
        ┌──────────────────────────────────────┘
        │
        │  ┌─────────────────────┐
        ├──│ market_data_agent   │ (Flash) → Stock prices, indices
        │  └─────────────────────┘
        │  ┌─────────────────────┐
        ├──│ news_sentiment_agent│ (Flash) → News analysis
        │  └─────────────────────┘
        │  ┌─────────────────────┐
        ├──│ financial_report_agent│ (Flash) → Earnings, ratios
        │  └─────────────────────┘
        │  ┌─────────────────────┐
        ├──│ regulatory_agent    │ (Flash) → HKEX announcements
        │  └─────────────────────┘
        │  ┌─────────────────────┐
        └──│ technical_analysis_agent│ (Flash) → RSI, MACD, signals
           └─────────────────────┘
                    │
        ┌───────────▼──────────────────────────────────┐
        │    Sandbox MCP Tools (localhost:8080)        │
        │  • Browser (navigate, scrape, interact)      │
        │  • Shell (data processing, curl, jq)         │
        │  • File (storage, caching)                   │
        │  • Jupyter (analytics, visualization)        │
        └──────────────────────────────────────────────┘
```

**How it works:**
1. User sends query to `hk_stock_research_agent` (root)
2. Root agent determines which sub-agents are needed
3. Root calls `transfer_to_agent(agent_name="market_data_agent")` etc.
4. Each sub-agent uses sandbox MCP tools and saves results to `context.state`
5. Root agent synthesizes all findings into comprehensive report

### Agents

| Agent | Type | Model | Purpose | Key Data Sources |
|-------|------|-------|---------|------------------|
| **hk_stock_research_agent** | Root | Gemini 2.5 Pro | Coordinates 5 sub-agents via transfer_to_agent() | N/A |
| **market_data_agent** | Sub | Gemini 2.5 Flash | Real-time HKEX stock prices and indices | HKEX, Yahoo Finance HK, AAStocks |
| **news_sentiment_agent** | Sub | Gemini 2.5 Flash | News aggregation and sentiment analysis | SCMP, Bloomberg HK, Reuters |
| **financial_report_agent** | Sub | Gemini 2.5 Flash | Company financials and earnings analysis | HKEXnews, Company IR pages |
| **regulatory_agent** | Sub | Gemini 2.5 Flash | HKEX announcements and SFC filings | HKEXnews, SFC |
| **technical_analysis_agent** | Sub | Gemini 2.5 Flash | Chart patterns and trading signals | TradingView, Investing.com |

### Example Queries

- **Simple**: "What's the current price of Tencent (0700)?"
- **Medium**: "Analyze sentiment around Alibaba (9988) this week"
- **Complex**: "Provide a comprehensive analysis of Tencent including price, news, financials, and technical signals"
- **Screening**: "Find oversold stocks (RSI < 30) in the Hang Seng Index"
- **Comparative**: "Compare Tencent (0700) vs Alibaba (9988) across all metrics"

### Documentation

- **[ADK_MULTI_AGENT_GUIDE.md](ADK_MULTI_AGENT_GUIDE.md)** - Complete guide to the ADK multi-agent pattern implementation
- **[DEMO_WORKFLOW.md](DEMO_WORKFLOW.md)** - Comprehensive demo scenarios showcasing sandbox MCP tool usage
- **[SANDBOX_INTEGRATION.md](SANDBOX_INTEGRATION.md)** - Detailed sandbox integration guide
- **[GEMINI.md](GEMINI.md)** - AI-assisted development guide

## Project Structure

This project is organized as follows:

```
research-agent/
├── app/                           # Core application code
│   ├── agents/                    # Multi-agent system (ADK pattern)
│   │   ├── __init__.py            # Agent exports
│   │   ├── hk_stock_research_agent.py  # Root agent (Gemini 2.5 Pro) with sub_agents
│   │   ├── market_data_agent.py   # Sub-agent: Market data specialist
│   │   ├── news_sentiment_agent.py # Sub-agent: News sentiment specialist
│   │   ├── financial_report_agent.py # Sub-agent: Financial analysis specialist
│   │   ├── regulatory_agent.py    # Sub-agent: Regulatory monitoring specialist
│   │   └── technical_analysis_agent.py # Sub-agent: Technical analysis specialist
│   ├── agent.py                   # Legacy single agent (for backward compatibility)
│   ├── server.py                  # FastAPI Backend server with multi-agent routing
│   └── utils/                     # Utility functions and helpers
│       ├── gcs.py                 # Google Cloud Storage utilities
│       ├── tracing.py             # OpenTelemetry tracing
│       ├── typing.py              # Pydantic models
│       ├── vertex_ai_mcp_toolset.py # Vertex AI MCP tool compatibility
│       └── schema_fixer.py        # JSON schema fixing
├── .cloudbuild/                   # CI/CD pipeline configurations for Google Cloud Build
├── deployment/                    # Infrastructure and deployment scripts
├── notebooks/                     # Jupyter notebooks for prototyping and evaluation
├── tests/                         # Unit, integration, and load tests
│   ├── integration/
│   │   ├── test_multi_agent.py    # Multi-agent system tests
│   │   ├── test_agent.py          # Agent stream tests
│   │   └── test_server_e2e.py     # End-to-end tests
│   └── unit/
├── Makefile                       # Makefile for common commands
├── GEMINI.md                      # AI-assisted development guide
├── DEMO_WORKFLOW.md               # Demo scenarios with sandbox tool usage
├── SANDBOX_INTEGRATION.md         # Sandbox integration guide
└── pyproject.toml                 # Project dependencies and configuration
```

## Requirements

Before you begin, ensure you have:
- **uv**: Python package manager (used for all dependency management in this project) - [Install](https://docs.astral.sh/uv/getting-started/installation/) ([add packages](https://docs.astral.sh/uv/concepts/dependencies/) with `uv add <package>`)
- **Google Cloud SDK**: For GCP services - [Install](https://cloud.google.com/sdk/docs/install)
- **Terraform**: For infrastructure deployment - [Install](https://developer.hashicorp.com/terraform/downloads)
- **make**: Build automation tool - [Install](https://www.gnu.org/software/make/) (pre-installed on most Unix-based systems)


## Quick Start (Local Testing)

Install required packages and launch the local development environment:

```bash
make install && make playground
```

## Commands

| Command              | Description                                                                                 |
| -------------------- | ------------------------------------------------------------------------------------------- |
| `make install`       | Install all required dependencies using uv                                                  |
| `make playground`    | Launch local development environment with backend and frontend - leveraging `adk web` command.|
| `make backend`       | Deploy agent to Cloud Run (use `IAP=true` to enable Identity-Aware Proxy) |
| `make local-backend` | Launch local development server |
| `make test`          | Run unit and integration tests                                                              |
| `make lint`          | Run code quality checks (codespell, ruff, mypy)                                             |
| `make setup-dev-env` | Set up development environment resources using Terraform                         |
| `uv run jupyter lab` | Launch Jupyter notebook                                                                     |

For full command options and usage, refer to the [Makefile](Makefile).


## Usage

This template follows a "bring your own agent" approach - you focus on your business logic, and the template handles everything else (UI, infrastructure, deployment, monitoring).

1. **Prototype:** Build your Generative AI Agent using the intro notebooks in `notebooks/` for guidance. Use Vertex AI Evaluation to assess performance.
2. **Integrate:** Import your agent into the app by editing `app/agent.py`.
3. **Test:** Explore your agent functionality using the Streamlit playground with `make playground`. The playground offers features like chat history, user feedback, and various input types, and automatically reloads your agent on code changes.
4. **Deploy:** Set up and initiate the CI/CD pipelines, customizing tests as necessary. Refer to the [deployment section](#deployment) for comprehensive instructions. For streamlined infrastructure deployment, simply run `uvx agent-starter-pack setup-cicd`. Check out the [`agent-starter-pack setup-cicd` CLI command](https://googlecloudplatform.github.io/agent-starter-pack/cli/setup_cicd.html). Currently supports GitHub with both Google Cloud Build and GitHub Actions as CI/CD runners.
5. **Monitor:** Track performance and gather insights using Cloud Logging, Tracing, and the Looker Studio dashboard to iterate on your application.

The project includes a `GEMINI.md` file that provides context for AI tools like Gemini CLI when asking questions about your template.


## Multi-Agent System API

The system exposes several REST API endpoints for interacting with the multi-agent system:

### Endpoints

#### List All Agents
```bash
GET http://localhost:8000/agents
```

Returns information about all 6 specialized agents, their capabilities, use cases, and data sources.

#### Get Agent Details
```bash
GET http://localhost:8000/agents/{agent_name}
```

Available agent names:
- `orchestrator_agent` - Coordinates all agents
- `market_data_agent` - Real-time market data
- `news_sentiment_agent` - News sentiment analysis
- `financial_report_agent` - Financial analysis
- `regulatory_agent` - Regulatory monitoring
- `technical_analysis_agent` - Technical indicators

#### Health Check
```bash
GET http://localhost:8000/health
```

Returns system health status and sandbox connection info.

### Using the Multi-Agent System

**Via Web UI** (Recommended):
```bash
make playground
# Navigate to http://localhost:8501
```

**Via API**:
The ADK automatically generates agent-specific endpoints. By default, queries are routed to the `hk_stock_research_agent` (root), which uses `transfer_to_agent()` to delegate to sub-agents.

**Example Queries**:
- "What's the price of Tencent (0700)?" → Root delegates to market_data_agent
- "Analyze Tencent comprehensively" → Root coordinates all 5 sub-agents sequentially
- "Find oversold stocks in HSI" → Root delegates to technical_analysis_agent + market_data_agent

See [DEMO_WORKFLOW.md](DEMO_WORKFLOW.md) for detailed examples.


## Deployment

> **Note:** For a streamlined one-command deployment of the entire CI/CD pipeline and infrastructure using Terraform, you can use the [`agent-starter-pack setup-cicd` CLI command](https://googlecloudplatform.github.io/agent-starter-pack/cli/setup_cicd.html). Currently supports GitHub with both Google Cloud Build and GitHub Actions as CI/CD runners.

### Dev Environment

You can test deployment towards a Dev Environment using the following command:

```bash
gcloud config set project <your-dev-project-id>
make backend
```


The repository includes a Terraform configuration for the setup of the Dev Google Cloud project.
See [deployment/README.md](deployment/README.md) for instructions.

### Production Deployment

The repository includes a Terraform configuration for the setup of a production Google Cloud project. Refer to [deployment/README.md](deployment/README.md) for detailed instructions on how to deploy the infrastructure and application.


## Monitoring and Observability
> You can use [this Looker Studio dashboard](https://lookerstudio.google.com/reporting/46b35167-b38b-4e44-bd37-701ef4307418/page/tEnnC
) template for visualizing events being logged in BigQuery. See the "Setup Instructions" tab to getting started.

The application uses OpenTelemetry for comprehensive observability with all events being sent to Google Cloud Trace and Logging for monitoring and to BigQuery for long term storage.
