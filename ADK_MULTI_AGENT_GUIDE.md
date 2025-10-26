# ADK Multi-Agent Pattern Guide

This guide explains how the Hong Kong Stock Market Research system implements Google ADK's multi-agent pattern.

## Overview

**Pattern**: Root Agent + Sub-Agents (Official ADK multi-agent pattern)

**Reference**: [Google ADK Multi-Agent Documentation](https://google.github.io/adk-docs/agents/multi-agents/)

## Architecture

### Root Agent
```python
# app/agents/hk_stock_research_agent.py

hk_stock_research_agent = Agent(
    name="hk_stock_research_agent",
    model="gemini-2.5-pro",
    instruction="""...delegation logic...""",
    sub_agents=[                    # ← Register sub-agents here
        market_data_agent,
        news_sentiment_agent,
        financial_report_agent,
        regulatory_agent,
        technical_analysis_agent,
    ],
    tools=[...],                    # Root can also have tools
)
```

### Sub-Agents
```python
# app/agents/market_data_agent.py

market_data_agent = Agent(
    name="market_data_agent",
    model="gemini-2.5-flash",
    instruction="""Get stock prices and market data...""",
    tools=[VertexAIMCPToolset(...)],  # Sub-agents have sandbox tools
)
```

## How It Works

### 1. User Query
User sends query to the root agent via ADK API:
```bash
curl -X POST http://localhost:8000/hk_stock_research_agent/query \
  -d '{"message": "What is the price of Tencent (0700)?"}'
```

### 2. Root Agent Delegation
Root agent analyzes the query and delegates to appropriate sub-agent(s):

**Simple Query (one sub-agent):**
```python
# Root agent instruction guides the LLM to call:
transfer_to_agent(agent_name="market_data_agent")
```

**Complex Query (multiple sub-agents):**
```python
# Root agent sequentially calls:
transfer_to_agent(agent_name="market_data_agent")
# Wait for completion, then:
transfer_to_agent(agent_name="news_sentiment_agent")
# Wait for completion, then:
transfer_to_agent(agent_name="financial_report_agent")
# ... and so on
```

### 3. Sub-Agent Execution
Each sub-agent:
1. Uses sandbox MCP tools to gather data
2. Processes the data (calculate metrics, analyze sentiment, etc.)
3. Saves results to `context.state` for the root agent

```python
# Example: market_data_agent saves to state
context.state['market_data'] = {
    'stock': '0700',
    'price': 368.00,
    'volume': 12500000,
    'market_cap': 3500000000000
}
```

### 4. Root Agent Synthesis
Root agent reads from `context.state` and synthesizes findings:
```python
# Root agent reads all sub-agent results:
market_data = context.state.get('market_data')
news_sentiment = context.state.get('news_sentiment')
financial_report = context.state.get('financial_report')
# ... etc

# Then creates comprehensive report
```

## Code Example

### Creating a Root Agent with Sub-Agents

```python
from google.adk.agents import Agent

# 1. Create sub-agents
market_agent = Agent(
    name="market_data_agent",
    model="gemini-2.5-flash",
    instruction="Get stock market data",
    tools=[sandbox_toolset]
)

news_agent = Agent(
    name="news_sentiment_agent",
    model="gemini-2.5-flash",
    instruction="Analyze news sentiment",
    tools=[sandbox_toolset]
)

# 2. Create root agent with sub_agents parameter
root_agent = Agent(
    name="hk_stock_research_agent",
    model="gemini-2.5-pro",
    instruction="""
    You coordinate sub-agents for HK stock research.

    For price queries:
      transfer_to_agent(agent_name="market_data_agent")

    For sentiment queries:
      transfer_to_agent(agent_name="news_sentiment_agent")

    For comprehensive analysis:
      1. transfer_to_agent(agent_name="market_data_agent")
      2. transfer_to_agent(agent_name="news_sentiment_agent")
      3. Synthesize results from context.state
    """,
    sub_agents=[market_agent, news_agent],  # ← Register here
    tools=[sandbox_toolset]  # Root can also have tools
)
```

### How Delegation Works

The root agent's instruction includes examples of when and how to call `transfer_to_agent()`:

```python
instruction="""
**Simple Query Example:**
User: "What's the price of Tencent?"
→ transfer_to_agent(agent_name="market_data_agent")

**Complex Query Example:**
User: "Analyze Tencent comprehensively"
→ Step 1: transfer_to_agent(agent_name="market_data_agent")
   (market_data_agent saves to context.state['market_data'])

→ Step 2: transfer_to_agent(agent_name="news_sentiment_agent")
   (news_sentiment_agent saves to context.state['news_sentiment'])

→ Step 3: transfer_to_agent(agent_name="financial_report_agent")
   (financial_report_agent saves to context.state['financial_report'])

→ Step 4: Read all data from context.state and synthesize report
"""
```

## Key Benefits of ADK Multi-Agent Pattern

1. **Automatic Parent-Child Relationship**
   - ADK automatically sets `parent_agent` on each sub-agent
   - Sub-agents can't be registered to multiple parents

2. **LLM-Driven Delegation**
   - The LLM decides when to call `transfer_to_agent()`
   - Based on the instruction and user query

3. **Shared Session State**
   - All agents (root + sub) share `context.state`
   - Sub-agents save results, root reads and synthesizes

4. **Clean Architecture**
   - Each sub-agent is focused and specialized
   - Root agent orchestrates without implementation details
   - Easy to add new sub-agents

## Project Structure

```
app/agents/
├── __init__.py                      # Exports root agent
├── hk_stock_research_agent.py       # Root agent (has sub_agents=[...])
├── market_data_agent.py             # Sub-agent
├── news_sentiment_agent.py          # Sub-agent
├── financial_report_agent.py        # Sub-agent
├── regulatory_agent.py              # Sub-agent
└── technical_analysis_agent.py      # Sub-agent
```

## Testing

```python
# Test that root has sub-agents
def test_root_has_sub_agents():
    assert len(hk_stock_research_agent.sub_agents) == 5

# Test that sub-agent names are correct
def test_sub_agent_names():
    sub_names = [a.name for a in hk_stock_research_agent.sub_agents]
    assert "market_data_agent" in sub_names
    assert "news_sentiment_agent" in sub_names
    # ... etc
```

## Running the System

```bash
# 1. Install dependencies
make install

# 2. Start sandbox (ensure running on localhost:8080)

# 3. Set environment variables
export SANDBOX_BASE_URL="http://localhost:8080"
export GOOGLE_CLOUD_PROJECT="your-project-id"

# 4. Start the server
make playground

# 5. Access web UI at http://localhost:8501
# All queries go to hk_stock_research_agent by default
```

## Example Interactions

### Simple Query (One Sub-Agent)
```
User: "What's the price of Tencent (0700)?"

Root → transfer_to_agent(agent_name="market_data_agent")
     → market_data_agent uses browser tools to fetch price
     → Returns: "Tencent (0700): HKD 368.00 (+2.3%)"
```

### Complex Query (Multiple Sub-Agents)
```
User: "Analyze Tencent (0700) comprehensively"

Root → transfer_to_agent(agent_name="market_data_agent")
     → Saves to context.state['market_data']

Root → transfer_to_agent(agent_name="news_sentiment_agent")
     → Saves to context.state['news_sentiment']

Root → transfer_to_agent(agent_name="financial_report_agent")
     → Saves to context.state['financial_report']

Root → transfer_to_agent(agent_name="regulatory_agent")
     → Saves to context.state['regulatory_updates']

Root → transfer_to_agent(agent_name="technical_analysis_agent")
     → Saves to context.state['technical_analysis']

Root → Reads all context.state data
     → Synthesizes comprehensive report:

# Comprehensive Analysis: Tencent Holdings (0700.HK)

## Market Data
Price: HKD 368.00 (+2.3%)
Volume: 12.5M
Market Cap: HKD 3.5T

## News Sentiment
Score: 0.65 (Positive)
15 articles analyzed
Key themes: Strong earnings, gaming recovery

## Financial Performance
Revenue: ¥154.6B (+10.3% YoY)
Net Income: ¥42.3B
EPS: ¥4.45

## Regulatory Updates
- Dividend: HKD 3.20/share
- Share buyback: HKD 10B program

## Technical Analysis
RSI: 55.2 (Neutral)
MACD: Bullish crossover
Signal: BUY

## Overall Rating: BUY (85% confidence)
```

## Comparison: Before vs After

### Before (Incorrect - Separate Standalone Agents)
```python
# ❌ Wrong approach - no parent-child relationship
orchestrator = Agent(name="orchestrator", ...)
market_agent = Agent(name="market_data", ...)
news_agent = Agent(name="news", ...)

# Each agent is independent
# Orchestrator must manually call APIs or use workarounds
```

### After (Correct - ADK Multi-Agent Pattern)
```python
# ✅ Correct approach - root with sub_agents
root = Agent(
    name="hk_stock_research_agent",
    sub_agents=[market_agent, news_agent],  # ← Register
)

# ADK handles:
# - Parent-child relationship
# - transfer_to_agent() routing
# - Shared context.state
```

## Resources

- [ADK Multi-Agent Documentation](https://google.github.io/adk-docs/agents/multi-agents/)
- [ADK GitHub](https://github.com/google/adk)
- This project's implementation: `app/agents/hk_stock_research_agent.py`
