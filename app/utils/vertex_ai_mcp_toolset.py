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
Vertex AI compatible MCP Toolset that fixes schema incompatibilities.
"""

from typing import Any, List
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_tool import McpTool
from google.genai.types import FunctionDeclaration, Schema


def fix_anyof_schema(schema: Any) -> Any:
    """
    Fix schemas with anyOf to be Vertex AI compatible.

    Vertex AI requires that when 'anyOf' is present, it must be the ONLY field.
    This function removes title, description, default, type, and other fields when anyOf is present.

    Args:
        schema: The schema object to fix

    Returns:
        Fixed schema object
    """
    if not isinstance(schema, dict):
        return schema

    # Check for both 'anyOf' (camelCase) and 'any_of' (snake_case from Pydantic)
    has_any_of = 'anyOf' in schema or 'any_of' in schema

    if has_any_of:
        # Get the anyOf/any_of value
        any_of_value = schema.get('anyOf') or schema.get('any_of')
        # If anyOf is present, ONLY keep any_of and recursively fix its contents
        return {"any_of": [fix_anyof_schema(item) for item in any_of_value]}

    # Make a copy to avoid modifying the original
    fixed = {}

    for key, value in schema.items():
        if key == "properties" and isinstance(value, dict):
            # Recursively fix all properties
            fixed[key] = {k: fix_anyof_schema(v) for k, v in value.items()}
        elif key == "items" and isinstance(value, dict):
            # Fix array items
            fixed[key] = fix_anyof_schema(value)
        elif isinstance(value, dict):
            # Recursively fix nested objects
            fixed[key] = fix_anyof_schema(value)
        elif isinstance(value, list):
            # Recursively fix lists
            fixed[key] = [fix_anyof_schema(item) if isinstance(item, dict) else item for item in value]
        else:
            fixed[key] = value

    return fixed


class VertexAICompatibleMcpTool(McpTool):
    """MCP Tool wrapper that fixes schemas for Vertex AI compatibility."""

    def _get_declaration(self) -> FunctionDeclaration:
        """Gets the function declaration with fixed schema for Vertex AI."""
        # Get the original declaration
        from google.adk.tools.mcp_tool.mcp_tool import _to_gemini_schema
        import logging
        logger = logging.getLogger(__name__)

        schema_dict = self._mcp_tool.inputSchema
        # Convert to Gemini schema (returns a Schema object)
        parameters_schema = _to_gemini_schema(schema_dict)

        # Convert Schema object to dict for fixing
        if isinstance(parameters_schema, Schema):
            parameters_dict = parameters_schema.model_dump(exclude_none=True)
        else:
            parameters_dict = parameters_schema

        # Log before fix
        if self.name == "sandbox_execute_code":
            logger.info(f"Tool {self.name} - Parameters BEFORE fix: {parameters_dict}")

        # Fix anyOf issues for Vertex AI
        fixed_parameters_dict = fix_anyof_schema(parameters_dict)

        # Log after fix
        if self.name == "sandbox_execute_code":
            logger.info(f"Tool {self.name} - Parameters AFTER fix: {fixed_parameters_dict}")

        # Convert back to Schema object
        if fixed_parameters_dict:
            parameters = Schema(**fixed_parameters_dict)
        else:
            parameters = None

        function_decl = FunctionDeclaration(
            name=self.name, description=self.description, parameters=parameters
        )
        return function_decl


class VertexAIMCPToolset(MCPToolset):
    """
    MCP Toolset that creates Vertex AI compatible tools.

    This toolset wraps MCP tools with VertexAICompatibleMcpTool to ensure
    all schemas are compatible with Vertex AI's function calling requirements.
    """

    async def get_tools(self, readonly_context=None) -> List[McpTool]:
        """
        Get tools with Vertex AI compatible schemas.

        Args:
            readonly_context: Optional readonly context (passed by ADK framework)

        Returns:
            List of MCP tools wrapped with Vertex AI compatibility fixes
        """
        # Get the original tools
        original_tools = await super().get_tools(readonly_context)

        # Wrap each tool with our Vertex AI compatible wrapper
        fixed_tools = []
        for tool in original_tools:
            # Create a new VertexAICompatibleMcpTool with the same configuration
            # We need to preserve all the original tool's attributes
            fixed_tool = VertexAICompatibleMcpTool(
                mcp_tool=tool._mcp_tool,
                mcp_session_manager=tool._mcp_session_manager,
                auth_scheme=tool._auth_config.auth_scheme if hasattr(tool, '_auth_config') and tool._auth_config else None,
                auth_credential=tool._auth_config.raw_auth_credential if hasattr(tool, '_auth_config') and tool._auth_config else None,
                require_confirmation=tool._require_confirmation if hasattr(tool, '_require_confirmation') else False,
                header_provider=getattr(tool, '_header_provider', None),
            )
            fixed_tools.append(fixed_tool)

        return fixed_tools
