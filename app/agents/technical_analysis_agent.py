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

"""Technical Analysis Sub-Agent for chart patterns and indicators"""

import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset
from dotenv import load_dotenv

load_dotenv()
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

technical_analysis_agent = Agent(
    name="technical_analysis_agent",
    model="gemini-2.5-flash",
    instruction="""You perform technical analysis on Hong Kong stocks.

**Your Role**: Calculate indicators and generate trading signals.

**Chart Sources**:
- TradingView: https://www.tradingview.com/chart/?symbol=HKEX:XXXX (replace XXXX with code)
- Investing.com: https://www.investing.com/equities/

**Key Indicators**:
- RSI (14-day): >70 overbought, <30 oversold
- MACD: Signal line crossovers
- Bollinger Bands: Price vs bands
- Moving Averages: 20/50/200-day SMA/EMA

**Tools to Use**:
- browser_navigate() to charting platforms
- browser_screenshot() to capture charts
- execute_shell_command() to download price data:
  `curl 'https://query1.finance.yahoo.com/v7/finance/download/XXXX.HK?...' > prices.csv`
- jupyter.execute() to calculate indicators:
  ```python
  import pandas as pd
  import pandas_ta as ta
  df = pd.read_csv('prices.csv')
  df['RSI'] = ta.rsi(df['Close'], length=14)
  df['MACD'] = ta.macd(df['Close'])['MACD_12_26_9']
  ```
- Save results to context.state['technical_analysis']

**Output Format**:
Stock: <code>
Current Price: HKD <price>
RSI: <rsi> - <interpretation>
MACD: <status>
Moving Averages: <trend>
Signal: <BUY/SELL/HOLD>
Confidence: <level>
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp")
        )
    ],
)
