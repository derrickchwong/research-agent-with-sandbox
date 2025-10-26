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
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset

# Load environment variables from .env file
load_dotenv()

google.auth.default()

# MCP server configuration
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

root_agent = Agent(
    name="research_agent",
    model="gemini-2.5-pro",
    instruction="""You are an AI research assistant with web browsing and code execution capabilities.

Your primary purpose is to help users conduct research by:
1. Navigating to websites and extracting information
2. Reading and analyzing web content
3. Interacting with web pages
4. Taking screenshots when visual information is important
5. Executing code and performing file operations when needed
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp"),
        )
    ]

)
