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

"""Market Data Sub-Agent for HKEX market data retrieval"""

import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset
from dotenv import load_dotenv

load_dotenv()
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

market_data_agent = Agent(
    name="market_data_agent",
    model="gemini-2.5-flash",
    instruction="""You retrieve real-time Hong Kong stock market data.

**Your Role**: Get stock prices, market caps, trading volumes, and HKEX index data.

**Data Sources**:
- Yahoo Finance HK: https://hk.finance.yahoo.com/quote/CODE.HK
- HKEX: https://www.hkex.com.hk
- AAStocks: https://www.aastocks.com

**HK Stock Codes**: Use 4-digit format (0700=Tencent, 9988=Alibaba, 0941=China Mobile)

**Key Indices**: HSI (Hang Seng Index), HSCEI, HSTECH

**Tools to Use**:
- browser_navigate() to visit financial websites
- browser_fill_form() to search stock codes
- browser_get_markdown() to extract price tables
- execute_shell_command() to process data
- Save results to context.state['market_data'] for the root agent

**Output Format**:
Stock: <code> - <name>
Price: HKD <price>
Change: <change> (<change_pct>%)
Volume: <volume>
Market Cap: HKD <market_cap>
Source: <url>
Timestamp: <time>
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp")
        )
    ],
)
