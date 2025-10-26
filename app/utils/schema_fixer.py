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
Schema fixer to make MCP tool schemas compatible with Vertex AI.

Vertex AI requires that when 'anyOf' is used in a schema, it must be the only field.
This module provides utilities to fix schemas that violate this requirement.
"""

from typing import Any, Dict


def fix_schema_for_vertex_ai(schema: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively fix JSON schemas to be compatible with Vertex AI.

    Removes title, description, and other fields from schemas that use 'anyOf',
    as Vertex AI requires 'anyOf' to be the only field when present.

    Args:
        schema: The JSON schema to fix

    Returns:
        The fixed schema
    """
    if not isinstance(schema, dict):
        return schema

    # Create a copy to avoid modifying the original
    fixed_schema = schema.copy()

    # If this schema has 'anyOf', remove all other fields except 'anyOf'
    if "anyOf" in fixed_schema:
        # Keep only anyOf and recursively fix its contents
        any_of_content = fixed_schema["anyOf"]
        fixed_schema = {
            "anyOf": [fix_schema_for_vertex_ai(item) for item in any_of_content]
        }
        return fixed_schema

    # Recursively fix nested schemas
    for key, value in list(fixed_schema.items()):
        if isinstance(value, dict):
            fixed_schema[key] = fix_schema_for_vertex_ai(value)
        elif isinstance(value, list):
            fixed_schema[key] = [
                fix_schema_for_vertex_ai(item) if isinstance(item, dict) else item
                for item in value
            ]

    return fixed_schema


def fix_tool_declaration(tool: Dict[str, Any]) -> Dict[str, Any]:
    """
    Fix a tool declaration to be compatible with Vertex AI.

    Args:
        tool: The tool declaration (function calling format)

    Returns:
        The fixed tool declaration
    """
    if not isinstance(tool, dict):
        return tool

    fixed_tool = tool.copy()

    # Fix the parameters schema if present
    if "parameters" in fixed_tool and isinstance(fixed_tool["parameters"], dict):
        fixed_tool["parameters"] = fix_schema_for_vertex_ai(fixed_tool["parameters"])

    # Handle different tool formats
    if "function" in fixed_tool and isinstance(fixed_tool["function"], dict):
        if "parameters" in fixed_tool["function"]:
            fixed_tool["function"]["parameters"] = fix_schema_for_vertex_ai(
                fixed_tool["function"]["parameters"]
            )

    return fixed_tool
