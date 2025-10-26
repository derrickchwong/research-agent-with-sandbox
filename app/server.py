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

import os

import google.auth
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from google.adk.cli.fast_api import get_fast_api_app
from google.cloud import logging as google_cloud_logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider, export

from app.utils.gcs import create_bucket_if_not_exists
from app.utils.tracing import CloudTraceLoggingSpanExporter
from app.utils.typing import Feedback

# Import sub-agents for API documentation (root_agent is in app/agent.py)
from app.agents import (
    market_data_agent,
    news_sentiment_agent,
    financial_report_agent,
    regulatory_agent,
    technical_analysis_agent,
)

_, project_id = google.auth.default()
logging_client = google_cloud_logging.Client()
logger = logging_client.logger(__name__)
allow_origins = (
    os.getenv("ALLOW_ORIGINS", "").split(",") if os.getenv("ALLOW_ORIGINS") else None
)
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

bucket_name = f"gs://{project_id}-research-agent-logs"
create_bucket_if_not_exists(
    bucket_name=bucket_name, project=project_id, location="us-central1"
)

provider = TracerProvider()
processor = export.BatchSpanProcessor(CloudTraceLoggingSpanExporter())
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# In-memory session configuration - no persistent storage
session_service_uri = None

app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    artifact_service_uri=bucket_name,
    allow_origins=allow_origins,
    session_service_uri=session_service_uri,
)
app.title = "HK Stock Market Research Multi-Agent System"
app.description = "Multi-agent system for comprehensive Hong Kong stock market research using Google ADK"


@app.post("/feedback")
def collect_feedback(feedback: Feedback) -> dict[str, str]:
    """Collect and log feedback.

    Args:
        feedback: The feedback data to log

    Returns:
        Success message
    """
    logger.log_struct(feedback.model_dump(), severity="INFO")
    return {"status": "success"}


@app.get("/agents")
def list_agents() -> JSONResponse:
    """List all available specialized agents in the multi-agent system.

    Returns:
        JSON response with agent information
    """
    agents_info = {
        "multi_agent_system": "Hong Kong Stock Market Research",
        "description": "ADK multi-agent system for comprehensive HK stock market analysis",
        "pattern": "Root agent with 5 specialist sub-agents using Google ADK multi-agent framework",
        "agents": [
            {
                "name": "hk_stock_research_agent",
                "type": "root",
                "model": "gemini-2.5-pro",
                "description": "Root agent that coordinates 5 specialist sub-agents using transfer_to_agent()",
                "use_cases": [
                    "All queries (simple and complex)",
                    "Automatically delegates to appropriate sub-agents",
                    "Synthesizes multi-agent results",
                ],
                "is_default": True,
                "sub_agents": [
                    "market_data_agent",
                    "news_sentiment_agent",
                    "financial_report_agent",
                    "regulatory_agent",
                    "technical_analysis_agent",
                ],
            },
            {
                "name": "market_data_agent",
                "type": "specialist",
                "model": "gemini-2.5-flash",
                "description": "Real-time HKEX data, stock prices, indices (HSI, HSCEI, HSTECH)",
                "use_cases": [
                    "Stock price queries",
                    "Market cap and valuation",
                    "Trading volume analysis",
                    "Index performance tracking",
                ],
                "key_sources": ["HKEX", "Yahoo Finance HK", "AAStocks"],
            },
            {
                "name": "news_sentiment_agent",
                "type": "specialist",
                "model": "gemini-2.5-flash",
                "description": "News aggregation and sentiment analysis for HK market",
                "use_cases": [
                    "Market sentiment analysis",
                    "News topic extraction",
                    "Company-specific news monitoring",
                    "Sentiment trend tracking",
                ],
                "key_sources": ["SCMP", "Bloomberg HK", "Reuters Asia"],
            },
            {
                "name": "financial_report_agent",
                "type": "specialist",
                "model": "gemini-2.5-flash",
                "description": "Company financials, earnings analysis, financial ratios",
                "use_cases": [
                    "Quarterly/annual report analysis",
                    "Financial ratio calculations",
                    "Profitability analysis",
                    "Period-over-period comparisons",
                ],
                "key_sources": ["HKEXnews", "Company IR pages"],
            },
            {
                "name": "regulatory_agent",
                "type": "specialist",
                "model": "gemini-2.5-flash",
                "description": "HKEX announcements, SFC filings, regulatory monitoring",
                "use_cases": [
                    "Corporate action monitoring",
                    "Trading halt/resumption tracking",
                    "Regulatory disclosure analysis",
                    "Material event detection",
                ],
                "key_sources": ["HKEXnews", "SFC"],
            },
            {
                "name": "technical_analysis_agent",
                "type": "specialist",
                "model": "gemini-2.5-flash",
                "description": "Chart patterns, technical indicators, trading signals",
                "use_cases": [
                    "Technical indicator calculation (RSI, MACD, etc.)",
                    "Chart pattern recognition",
                    "Support/resistance level identification",
                    "Trading signal generation",
                ],
                "key_sources": ["TradingView", "Investing.com"],
            },
        ],
        "sandbox_tools": {
            "browser": [
                "navigate",
                "get_text",
                "get_markdown",
                "get_elements",
                "click",
                "fill_form",
                "scroll",
                "screenshot",
            ],
            "shell": ["execute_command"],
            "file": ["read", "write", "list", "search"],
            "jupyter": ["execute"],
        },
        "adk_pattern": "Multi-Agent with Sub-Agents",
        "delegation_method": "transfer_to_agent(agent_name='...')",
        "usage": {
            "default_agent": "hk_stock_research_agent (automatically delegates to sub-agents)",
            "direct_access": "Can access sub-agents directly if needed",
            "recommended": "Use root agent for all queries - it handles delegation automatically",
        },
    }

    return JSONResponse(content=agents_info)


@app.get("/agents/{agent_name}")
def get_agent_info(agent_name: str) -> JSONResponse:
    """Get detailed information about a specific agent.

    Args:
        agent_name: Name of the agent

    Returns:
        JSON response with agent details
    """
    agents_map = {
        "hk_stock_research_agent": {
            "name": "hk_stock_research_agent",
            "type": "root",
            "description": "Root Agent - Coordinates 5 specialist sub-agents using ADK multi-agent pattern",
            "capabilities": [
                "Automatic delegation via transfer_to_agent()",
                "Multi-agent coordination and orchestration",
                "Result synthesis from sub-agent context.state",
                "Comprehensive report generation",
            ],
            "sub_agents": [
                "market_data_agent",
                "news_sentiment_agent",
                "financial_report_agent",
                "regulatory_agent",
                "technical_analysis_agent",
            ],
            "example_queries": [
                "Analyze Tencent (0700) comprehensively",
                "What stocks should I buy today?",
                "Compare 0700 vs 9988 across all metrics",
                "Find oversold stocks in HSI",
            ],
        },
        "market_data_agent": {
            "name": "market_data_agent",
            "description": "Market Data Agent - Real-time HKEX data specialist",
            "capabilities": [
                "Stock price retrieval (real-time and historical)",
                "Index tracking (HSI, HSCEI, HSTECH)",
                "Market capitalization and valuation metrics",
                "Trading volume analysis",
            ],
            "example_queries": [
                "What's the current price of Tencent (0700)?",
                "Get HSI performance today",
                "Find top 10 stocks by trading volume",
                "Compare market caps of 0700 and 9988",
            ],
        },
        "news_sentiment_agent": {
            "name": "news_sentiment_agent",
            "description": "News Sentiment Agent - Market news analysis specialist",
            "capabilities": [
                "News aggregation from HK sources",
                "Sentiment scoring (-1 to +1)",
                "Topic and trend extraction",
                "Company-specific news monitoring",
            ],
            "example_queries": [
                "What's the sentiment around Alibaba (9988)?",
                "Analyze tech sector news sentiment this week",
                "Find the most talked-about stocks today",
                "Get news sentiment before and after earnings",
            ],
        },
        "financial_report_agent": {
            "name": "financial_report_agent",
            "description": "Financial Report Agent - Company financials specialist",
            "capabilities": [
                "Financial statement analysis",
                "Ratio calculations (P/E, ROE, debt-to-equity)",
                "Earnings analysis and trends",
                "Period-over-period comparisons",
            ],
            "example_queries": [
                "Analyze Tencent's latest quarterly earnings",
                "Calculate P/E ratios for all HSI stocks",
                "Compare Alibaba's profit margins over 4 quarters",
                "Find companies with improving ROE",
            ],
        },
        "regulatory_agent": {
            "name": "regulatory_agent",
            "description": "Regulatory Agent - HKEX disclosure monitoring specialist",
            "capabilities": [
                "HKEX announcement monitoring",
                "SFC filing tracking",
                "Material event detection",
                "Corporate action monitoring (M&A, dividends, etc.)",
            ],
            "example_queries": [
                "Get all announcements for 0700 today",
                "Find any profit warnings this week",
                "Monitor trading halts in the last 24 hours",
                "List all dividend announcements this month",
            ],
        },
        "technical_analysis_agent": {
            "name": "technical_analysis_agent",
            "description": "Technical Analysis Agent - Chart and indicator specialist",
            "capabilities": [
                "Technical indicator calculation (RSI, MACD, Bollinger Bands)",
                "Moving average analysis",
                "Chart pattern recognition",
                "Trading signal generation",
            ],
            "example_queries": [
                "Calculate RSI for Tencent (0700)",
                "Is HSI showing a golden cross?",
                "Find stocks with MACD bullish crossover",
                "Generate trading signals for 9988",
            ],
        },
    }

    if agent_name not in agents_map:
        return JSONResponse(
            status_code=404,
            content={
                "error": "Agent not found",
                "available_agents": list(agents_map.keys()),
            },
        )

    return JSONResponse(content=agents_map[agent_name])


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint for the multi-agent system.

    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "system": "HK Stock Market Research Multi-Agent System",
        "pattern": "ADK Multi-Agent with Root + Sub-Agents",
        "root_agent": "hk_stock_research_agent",
        "sub_agents": "5 (market_data, news_sentiment, financial_report, regulatory, technical_analysis)",
        "sandbox_connected": SANDBOX_BASE_URL,
    }


# Main execution
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
