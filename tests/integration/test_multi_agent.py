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
Integration tests for ADK multi-agent system
Tests the root agent + sub-agents pattern
"""

import pytest
from app.agent import root_agent  # The actual root agent ADK uses
from app.agents import (
    market_data_agent,
    news_sentiment_agent,
    financial_report_agent,
    regulatory_agent,
    technical_analysis_agent,
)


class TestMultiAgentSystem:
    """Test suite for ADK multi-agent pattern with root + sub-agents"""

    def test_root_agent_initialized(self):
        """Test that root agent is properly initialized"""
        assert root_agent is not None
        assert hasattr(root_agent, "name")
        assert hasattr(root_agent, "model")
        assert hasattr(root_agent, "instruction")
        assert hasattr(root_agent, "sub_agents")
        assert hasattr(root_agent, "tools")

    def test_root_agent_has_sub_agents(self):
        """Test that root agent has 5 sub-agents registered"""
        assert len(root_agent.sub_agents) == 5

        # Get sub-agent names
        sub_agent_names = [agent.name for agent in root_agent.sub_agents]

        expected_sub_agents = [
            "market_data_agent",
            "news_sentiment_agent",
            "financial_report_agent",
            "regulatory_agent",
            "technical_analysis_agent",
        ]

        for expected_name in expected_sub_agents:
            assert expected_name in sub_agent_names

    def test_all_agents_initialized(self):
        """Test that all agents (root and sub-agents) are properly initialized"""
        agents = [
            root_agent,
            market_data_agent,
            news_sentiment_agent,
            financial_report_agent,
            regulatory_agent,
            technical_analysis_agent,
        ]

        for agent in agents:
            assert agent is not None
            assert hasattr(agent, "name")
            assert hasattr(agent, "model")
            assert hasattr(agent, "instruction")
            assert hasattr(agent, "tools")

    def test_agent_names(self):
        """Test that all agents have correct names"""
        assert root_agent.name == "hk_stock_research_agent"

        expected_names = {
            "market_data_agent": market_data_agent,
            "news_sentiment_agent": news_sentiment_agent,
            "financial_report_agent": financial_report_agent,
            "regulatory_agent": regulatory_agent,
            "technical_analysis_agent": technical_analysis_agent,
        }

        for expected_name, agent in expected_names.items():
            assert agent.name == expected_name

    def test_agent_models(self):
        """Test that agents use correct models"""
        # Sub-agents use Flash
        flash_agents = [
            market_data_agent,
            news_sentiment_agent,
            financial_report_agent,
            regulatory_agent,
            technical_analysis_agent,
        ]

        for agent in flash_agents:
            assert "flash" in agent.model.lower()

        # Root agent uses Pro
        assert "pro" in root_agent.model.lower()

    def test_agent_tools_configured(self):
        """Test that all agents have MCP tools configured"""
        agents = [
            root_agent,
            market_data_agent,
            news_sentiment_agent,
            financial_report_agent,
            regulatory_agent,
            technical_analysis_agent,
        ]

        for agent in agents:
            assert len(agent.tools) > 0
            # Each agent should have VertexAIMCPToolset
            assert any("MCP" in str(type(tool)) for tool in agent.tools)

    def test_agent_instructions_contain_hk_context(self):
        """Test that agents have HK market-specific instructions"""
        hk_keywords = ["hong kong", "hk", "hkex", "hsi"]

        agents = [
            market_data_agent,
            news_sentiment_agent,
            financial_report_agent,
            regulatory_agent,
            technical_analysis_agent,
        ]

        for agent in agents:
            instruction_lower = agent.instruction.lower()
            assert any(keyword in instruction_lower for keyword in hk_keywords)

    def test_root_agent_knows_all_sub_agents(self):
        """Test that root agent has knowledge of all sub-agents"""
        root_instruction = root_agent.instruction.lower()

        # Check for sub-agent names in instruction
        agent_names = [
            "market_data_agent",
            "news_sentiment_agent",
            "financial_report_agent",
            "regulatory_agent",
            "technical_analysis_agent",
        ]

        for agent_name in agent_names:
            assert agent_name in root_instruction

        # Check for delegation method
        assert "transfer_to_agent" in root_instruction

    def test_adk_multi_agent_pattern(self):
        """Test that ADK multi-agent pattern is correctly implemented"""
        # Root agent should have sub_agents attribute
        assert hasattr(root_agent, "sub_agents")
        assert len(root_agent.sub_agents) == 5

        # Each sub-agent should have parent_agent set by ADK
        for sub_agent in root_agent.sub_agents:
            # ADK sets parent_agent on each sub-agent automatically
            assert hasattr(sub_agent, "parent_agent") or hasattr(sub_agent, "_parent_agent")

    @pytest.mark.asyncio
    async def test_market_data_agent_stream(self):
        """Test market data agent can stream responses"""
        # This is a basic test to ensure the agent can be invoked
        # In a real test, you would mock the sandbox tools
        assert market_data_agent.name == "market_data_agent"
        assert market_data_agent.model == "gemini-2.5-flash"

    @pytest.mark.asyncio
    async def test_root_agent_coordination(self):
        """Test root agent can coordinate multiple sub-agents"""
        # Verify root agent has multi-agent coordination instructions
        assert "transfer_to_agent" in root_agent.instruction.lower()
        assert "synthesize" in root_agent.instruction.lower()
        assert "context.state" in root_agent.instruction.lower()


class TestAgentSpecializations:
    """Test agent-specific specializations"""

    def test_market_data_agent_specialization(self):
        """Test market data agent has stock price and data retrieval focus"""
        instruction = market_data_agent.instruction.lower()
        assert "price" in instruction
        assert "stock" in instruction
        assert any(source in instruction for source in ["yahoo", "hkex", "aastocks"])

    def test_news_sentiment_agent_specialization(self):
        """Test news sentiment agent has sentiment analysis focus"""
        instruction = news_sentiment_agent.instruction.lower()
        assert "sentiment" in instruction
        assert "news" in instruction
        assert any(source in instruction for source in ["scmp", "bloomberg", "reuters"])

    def test_financial_report_agent_specialization(self):
        """Test financial report agent has financial analysis focus"""
        instruction = financial_report_agent.instruction.lower()
        assert any(
            term in instruction
            for term in ["financial", "earnings", "ratio", "revenue", "profit"]
        )
        assert "hkexnews" in instruction

    def test_regulatory_agent_specialization(self):
        """Test regulatory agent has regulatory monitoring focus"""
        instruction = regulatory_agent.instruction.lower()
        assert any(
            term in instruction
            for term in ["regulatory", "announcement", "disclosure", "sfc"]
        )
        assert "hkexnews" in instruction

    def test_technical_analysis_agent_specialization(self):
        """Test technical analysis agent has chart analysis focus"""
        instruction = technical_analysis_agent.instruction.lower()
        assert any(
            term in instruction
            for term in ["rsi", "macd", "technical", "indicator", "chart"]
        )
        assert any(
            source in instruction
            for source in ["tradingview", "investing.com"]
        )


class TestSandboxToolIntegration:
    """Test sandbox MCP tool integration"""

    def test_agents_have_sandbox_connection(self):
        """Test that agents are configured to connect to sandbox"""
        # All agents (root + sub-agents) should have MCP toolset with sandbox connection
        agents = [
            root_agent,
            market_data_agent,
            news_sentiment_agent,
            financial_report_agent,
            regulatory_agent,
            technical_analysis_agent,
        ]

        for agent in agents:
            assert len(agent.tools) > 0
            # Verify MCP toolset is configured
            toolset = agent.tools[0]
            assert hasattr(toolset, "connection_params")

    def test_sandbox_tools_mentioned_in_instructions(self):
        """Test that agent instructions reference sandbox tools appropriately"""
        # Market data agent should mention browser tools
        assert any(
            tool in market_data_agent.instruction.lower()
            for tool in ["browser", "navigate", "markdown"]
        )

        # News agent should mention browser and jupyter tools
        assert any(
            tool in news_sentiment_agent.instruction.lower()
            for tool in ["browser", "jupyter", "sentiment"]
        )

        # Technical agent should mention jupyter for calculations
        assert any(
            tool in technical_analysis_agent.instruction.lower()
            for tool in ["jupyter", "execute", "pandas"]
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
