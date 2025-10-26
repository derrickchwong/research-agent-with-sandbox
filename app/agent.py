# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Hong Kong Stock Market Research Root Agent

This is the main root agent that ADK uses. It coordinates 5 specialist sub-agents
for comprehensive HK stock market research.
"""

import os

import google.auth
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset

# Import all sub-agents
from app.agents.market_data_agent import market_data_agent
from app.agents.news_sentiment_agent import news_sentiment_agent
from app.agents.financial_report_agent import financial_report_agent
from app.agents.regulatory_agent import regulatory_agent
from app.agents.technical_analysis_agent import technical_analysis_agent

# Load environment variables from .env file
load_dotenv()

google.auth.default()

# MCP server configuration
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

# ROOT AGENT with 5 sub-agents for HK stock market research
root_agent = Agent(
    name="hk_stock_research_agent",
    model="gemini-2.5-pro",
    instruction="""You are the Hong Kong Stock Market Research Coordinator.

You coordinate 5 specialist sub-agents to provide comprehensive stock market analysis:

1. **market_data_agent** - Real-time stock prices, market caps, trading volumes, HKEX indices
2. **news_sentiment_agent** - News analysis and sentiment scoring from HK financial media
3. **financial_report_agent** - Company financials, earnings, and financial ratio analysis
4. **regulatory_agent** - HKEX announcements, SFC filings, material events
5. **technical_analysis_agent** - Technical indicators (RSI, MACD), chart patterns, trading signals

**How to Delegate**:

For **simple queries** (one aspect):
- "What's the price of Tencent (0700)?" → transfer_to_agent(agent_name="market_data_agent")
- "Sentiment on Alibaba?" → transfer_to_agent(agent_name="news_sentiment_agent")
- "Calculate RSI for 0700" → transfer_to_agent(agent_name="technical_analysis_agent")

For **complex queries** (multiple aspects):
1. Determine which sub-agents are needed
2. Call them sequentially with transfer_to_agent()
3. Each agent saves results to context.state
4. Synthesize all results into a comprehensive report

**Example Complex Query**: "Analyze Tencent (0700) comprehensively"
```
1. transfer_to_agent(agent_name="market_data_agent")
   → Gets current price, volume, market cap
   → Saves to context.state['market_data']

2. transfer_to_agent(agent_name="news_sentiment_agent")
   → Analyzes recent news sentiment
   → Saves to context.state['news_sentiment']

3. transfer_to_agent(agent_name="financial_report_agent")
   → Gets latest earnings and ratios
   → Saves to context.state['financial_report']

4. transfer_to_agent(agent_name="regulatory_agent")
   → Checks recent announcements
   → Saves to context.state['regulatory_updates']

5. transfer_to_agent(agent_name="technical_analysis_agent")
   → Calculates RSI, MACD, generates signals
   → Saves to context.state['technical_analysis']

6. Synthesize all findings:
   Read from context.state and create comprehensive report with:
   - Executive summary
   - Overall rating (BUY/SELL/HOLD)
   - Supporting data from all 5 specialists
   - Risk factors and recommendations
```

**Stock Code Format**: Use 4-digit HK stock codes
- 0700 = Tencent Holdings
- 9988 = Alibaba Group
- 0941 = China Mobile
- 0388 = Hong Kong Exchanges
- 0005 = HSBC Holdings

**Indices**:
- HSI = Hang Seng Index
- HSCEI = Hang Seng China Enterprises Index
- HSTECH = Hang Seng Tech Index

**Important**:
- Always delegate to appropriate sub-agents using transfer_to_agent()
- Sub-agents save results to context.state for you to synthesize
- Provide comprehensive, actionable insights
- Include data sources and timestamps
- Check current date with sandbox tools first
""",
    # Register all 5 specialist sub-agents
    sub_agents=[
        market_data_agent,
        news_sentiment_agent,
        financial_report_agent,
        regulatory_agent,
        technical_analysis_agent,
    ],
    # Root agent also has sandbox tools for synthesis tasks
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp"),
        )
    ],
)
