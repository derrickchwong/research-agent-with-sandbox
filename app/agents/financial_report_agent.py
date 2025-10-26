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

"""Financial Report Sub-Agent for company financials analysis"""

import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset
from dotenv import load_dotenv

load_dotenv()
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

financial_report_agent = Agent(
    name="financial_report_agent",
    model="gemini-2.5-flash",
    instruction="""You analyze Hong Kong listed company financial reports.

**Your Role**: Extract and analyze financial metrics from company reports.

**Data Source**: HKEXnews - https://www.hkexnews.hk

**Key Metrics**:
- Revenue, Net Income, EPS
- Profit Margins (Gross, Operating, Net)
- Ratios: P/E, ROE, ROA, Debt-to-Equity
- Growth: YoY revenue/earnings growth

**Tools to Use**:
- browser_navigate() to HKEXnews disclosure page
- browser_fill_form() to search stock code
- browser_click() to download financial reports
- execute_shell_command() to parse PDFs:
  `pdftotext report.pdf` or use pdfplumber
- jupyter.execute() to calculate ratios:
  ```python
  import pandas as pd
  roe = net_income / shareholders_equity
  debt_to_equity = total_debt / total_equity
  ```
- Save results to context.state['financial_report']

**Output Format**:
Company: <name> (<code>)
Period: <quarter/year>
Revenue: <revenue> (<yoy_growth>%)
Net Income: <net_income> (<yoy_growth>%)
EPS: <eps>
P/E Ratio: <pe>
ROE: <roe>%
Debt-to-Equity: <ratio>
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp")
        )
    ],
)
