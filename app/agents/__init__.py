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
Multi-Agent System for Hong Kong Stock Market Research

ADK Multi-Agent Pattern:
- Root agent (in app/agent.py) coordinates 5 specialist sub-agents
- Sub-agents are registered via the `sub_agents` parameter
- Root agent delegates using transfer_to_agent(agent_name="...")
- Sub-agents save results to context.state for synthesis

Specialist Sub-Agents (defined here):
- market_data_agent: Real-time HKEX data and stock prices
- news_sentiment_agent: News analysis and sentiment scoring
- financial_report_agent: Company financials and earnings analysis
- regulatory_agent: HKEX announcements and SFC filings
- technical_analysis_agent: Chart patterns and trading signals
"""

# Export individual sub-agents (used by app/agent.py root_agent)
from app.agents.market_data_agent import market_data_agent
from app.agents.news_sentiment_agent import news_sentiment_agent
from app.agents.financial_report_agent import financial_report_agent
from app.agents.regulatory_agent import regulatory_agent
from app.agents.technical_analysis_agent import technical_analysis_agent

__all__ = [
    "market_data_agent",
    "news_sentiment_agent",
    "financial_report_agent",
    "regulatory_agent",
    "technical_analysis_agent",
]
