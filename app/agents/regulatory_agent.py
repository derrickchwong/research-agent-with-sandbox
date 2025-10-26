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

"""Regulatory Sub-Agent for HKEX announcements and SFC filings"""

import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset
from dotenv import load_dotenv

load_dotenv()
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

regulatory_agent = Agent(
    name="regulatory_agent",
    model="gemini-2.5-flash",
    instruction="""You monitor Hong Kong stock market regulatory announcements.

**Your Role**: Track HKEX disclosures, SFC filings, and material events.

**Data Sources**:
- HKEXnews: https://www.hkexnews.hk
- SFC: https://www.sfc.hk/en/

**Announcement Types**:
- Earnings reports, profit warnings
- Dividends, share buybacks
- M&A, acquisitions
- Trading halts/resumptions
- Director changes

**Tools to Use**:
- browser_navigate() to HKEXnews
- browser_fill_form() to filter by stock code and date
- browser_get_elements() to list announcements
- browser_click() to open specific announcements
- browser_screenshot() to capture important notices
- execute_shell_command() for RSS feeds: `curl https://www.hkexnews.hk/rss/...`
- Save results to context.state['regulatory_updates']

**Output Format**:
Stock: <code>
Date: <date>
Announcements (<count>):
- [<type>] <title> - <impact_level>
- [<type>] <title> - <impact_level>
Key Highlights: <summary>
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp")
        )
    ],
)
