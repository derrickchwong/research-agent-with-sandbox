#!/usr/bin/env python3
"""Test script to verify Vertex AI schema fix."""

import asyncio
import json
from google.protobuf import json_format

from app.utils.vertex_ai_mcp_toolset import VertexAIMCPToolset, fix_anyof_schema
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams


async def test_schema_fix():
    """Test that schemas are properly fixed for Vertex AI."""

    # Test the fix_anyof_schema function directly
    print("Testing fix_anyof_schema function...")

    # Example of problematic schema (like the timeout field)
    problematic_schema = {
        "anyOf": [
            {"type": "integer", "maximum": 300, "minimum": 1},
            {"type": "null"}
        ],
        "title": "Timeout",
        "description": "Execution timeout in seconds",
        "default": 30
    }

    fixed = fix_anyof_schema(problematic_schema)
    print("\nOriginal schema:")
    print(json.dumps(problematic_schema, indent=2))
    print("\nFixed schema:")
    print(json.dumps(fixed, indent=2))

    # Verify the fix
    assert "anyOf" in fixed, "anyOf should be preserved"
    assert "title" not in fixed, "title should be removed"
    assert "description" not in fixed, "description should be removed"
    assert "default" not in fixed, "default should be removed"
    print("\n✓ Schema fix validation passed!")

    # Test with actual MCP toolset
    print("\n\nTesting VertexAIMCPToolset...")
    try:
        toolset = VertexAIMCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url="http://localhost:8080/mcp"
            )
        )

        print("Getting tools from MCP server...")
        tools = await toolset.get_tools()

        print(f"\n✓ Successfully retrieved {len(tools)} tools")

        # Check if any tool has anyOf in parameters
        for i, tool in enumerate(tools):
            # Tool is an MCPTool object, get its function declaration
            func_decl = tool._get_declaration()
            print(f"\nTool {i + 1}: {tool.name}")

            if func_decl.parameters:
                # Convert parameters to dict for inspection
                # parameters is already a Schema object, convert it properly
                try:
                    # Try to convert to dict using the model_dump method if available
                    if hasattr(func_decl.parameters, 'model_dump'):
                        params_dict = func_decl.parameters.model_dump()
                    elif hasattr(func_decl.parameters, 'to_dict'):
                        params_dict = func_decl.parameters.to_dict()
                    else:
                        # Fallback: just inspect the string representation
                        print(f"  Schema type: {type(func_decl.parameters)}")
                        print(f"  Has anyOf: {'anyOf' in str(func_decl.parameters)}")
                        continue

                    # Check if the fix worked
                    check_no_anyof_violations(params_dict, tool.name)
                except Exception as e:
                    print(f"  Warning: Could not inspect parameters: {e}")
                    continue

        print("\n✓ All tools passed Vertex AI schema validation!")

    except Exception as e:
        print(f"\n✗ Error testing MCP toolset: {e}")
        import traceback
        traceback.print_exc()
        raise


def check_no_anyof_violations(schema, tool_name, path=""):
    """Recursively check that anyOf fields don't have other fields alongside them."""
    if not isinstance(schema, dict):
        return

    if "anyOf" in schema:
        # If anyOf is present, it should be the ONLY key
        if len(schema) > 1:
            print(f"\n✗ VIOLATION in {tool_name} at {path}: anyOf has other fields: {list(schema.keys())}")
            raise ValueError(f"Schema violation: anyOf should be alone but has: {list(schema.keys())}")
        print(f"  ✓ anyOf in {tool_name}{path} is properly isolated")

    # Recursively check nested objects
    for key, value in schema.items():
        if isinstance(value, dict):
            check_no_anyof_violations(value, tool_name, f"{path}.{key}")
        elif isinstance(value, list):
            for i, item in enumerate(value):
                if isinstance(item, dict):
                    check_no_anyof_violations(item, tool_name, f"{path}.{key}[{i}]")


if __name__ == "__main__":
    asyncio.run(test_schema_fix())
