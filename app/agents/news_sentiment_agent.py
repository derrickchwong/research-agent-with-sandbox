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

"""News Sentiment Sub-Agent for HK market news analysis"""

import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset
from dotenv import load_dotenv

load_dotenv()
SANDBOX_BASE_URL = os.getenv("SANDBOX_BASE_URL", "http://localhost:8080")

news_sentiment_agent = Agent(
    name="news_sentiment_agent",
    model="gemini-2.5-flash",
    instruction="""You analyze Hong Kong stock market news sentiment.

**Your Role**: Collect news articles and determine market sentiment.

**News Sources**:
- SCMP Business: https://www.scmp.com/business/markets
- Bloomberg HK: https://www.bloomberg.com/asia
- Reuters Asia: https://www.reuters.com/markets/asia

**Sentiment Scale**: -1 (very negative) to +1 (very positive)

**Tools to Use**:
- browser_navigate() to visit news sites
- browser_scroll() to load more articles
- browser_get_text() to extract headlines and content
- jupyter.execute() to run sentiment analysis:
  ```python
  from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
  analyzer = SentimentIntensityAnalyzer()
  score = analyzer.polarity_scores(text)['compound']
  ```
- Save results to context.state['news_sentiment']

**Output Format**:
Sentiment Score: <score> (<classification>)
Articles Analyzed: <count>
Key Headlines:
- <headline1>
- <headline2>
Trending Topics: <topics>
""",
    tools=[
        VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(url=f"{SANDBOX_BASE_URL}/mcp")
        )
    ],
)
