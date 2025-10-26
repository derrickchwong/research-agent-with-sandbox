# AIO Sandbox Integration Guide

## Overview

The research agent now uses the **agent-sandbox Python SDK** directly, similar to the LangChain pattern, instead of making HTTP calls to the MCP endpoint. This provides a cleaner, more Pythonic interface to the sandbox capabilities.

## Architecture

```
Research Agent (Gemini 2.5 Flash)
    ↓ (calls Python functions)
Sandbox Tool Wrappers (Python functions in agent.py)
    ↓ (uses SDK)
agent_sandbox.Sandbox Client
    ↓ (HTTP to AIO Sandbox)
AIO Sandbox (localhost:8080)
    ↓ (executes)
Browser/Shell/File Operations
```

This is similar to the LangChain pattern:

```python
from agent_sandbox import Sandbox

# LangChain pattern
class SandboxTool(BaseTool):
    name = "sandbox_execute"
    description = "Execute commands in AIO Sandbox"

    def _run(self, command: str) -> str:
        client = Sandbox(base_url="http://localhost:8080")
        result = client.shell.exec_command(command=command)
        return result.data.output

# Our ADK pattern
sandbox = Sandbox(
    base_url="http://localhost:8080",
    session_id="your-session-id"
)

def execute_shell_command(command: str) -> str:
    """Execute a shell command in the sandbox."""
    result = sandbox.shell.exec_command(command=command)
    return str(result.data.output)
```

## Configuration

### Environment Variables

Set these environment variables before running the agent:

```bash
export SANDBOX_BASE_URL="http://localhost:8080"
export SANDBOX_SESSION_ID="06fc55ce59507526f4f022c046ab9af0e0a5d71d14ce3858f553c3069d9c4858"
```

Or use defaults:
- `SANDBOX_BASE_URL`: defaults to `http://localhost:8080`
- `SANDBOX_SESSION_ID`: defaults to the session ID above

## Available Tools

The research agent has 9 tools organized by category:

### Browser Navigation
- **`browser_navigate(url: str)`** - Navigate to any URL
  ```python
  browser_navigate("https://example.com")
  ```

### Content Extraction
- **`browser_get_text()`** - Get page content as plain text
  ```python
  content = browser_get_text()
  ```

- **`browser_get_markdown()`** - Get page content formatted as markdown
  ```python
  markdown = browser_get_markdown()
  ```

### Browser Interaction
- **`browser_get_elements()`** - List all interactive elements with indices
  ```python
  elements = browser_get_elements()
  # Returns: "0: <button>Submit</button>\n1: <a href='/about'>About</a>..."
  ```

- **`browser_click(index: int)`** - Click an element by index
  ```python
  browser_click(0)  # Click the first element
  ```

- **`browser_fill_form(value: str, index: int = None, selector: str = None)`** - Fill input fields
  ```python
  browser_fill_form("search query", index=2)
  # or
  browser_fill_form("search query", selector="#search-box")
  ```

- **`browser_scroll(direction: str = "down", amount: int = 500)`** - Scroll the page
  ```python
  browser_scroll("down", 1000)  # Scroll down 1000px
  browser_scroll("up", 500)     # Scroll up 500px
  ```

### Visual Tools
- **`browser_screenshot(full_page: bool = False)`** - Capture screenshots
  ```python
  browser_screenshot(full_page=True)
  ```

### Shell Commands
- **`execute_shell_command(command: str)`** - Execute shell commands in the sandbox
  ```python
  execute_shell_command("ls -la")
  execute_shell_command("cat file.txt | grep 'pattern'")
  ```

## Installation

1. Install dependencies:

```bash
# Using pip
pip install -e .

# Or using uv
uv sync
```

2. The following packages are now required:
   - `agent-sandbox>=0.1.0` - AIO Sandbox Python SDK
   - `google-adk>=1.15.0` - Google ADK for agent framework
   - Other existing dependencies (fastapi, uvicorn, etc.)

## Usage Examples

### Basic Web Research

```python
from app.agent import root_agent

# The agent will automatically use sandbox tools
response = root_agent.query("Research the latest Python 3.13 features")

# The agent will:
# 1. Navigate to relevant websites (e.g., python.org)
# 2. Extract content using browser_get_markdown()
# 3. Click links using browser_get_elements() + browser_click()
# 4. Scroll to read more content
# 5. Provide a well-cited summary
```

### Research with Data Processing

```python
response = root_agent.query(
    "Find the top 5 Python libraries on GitHub and save their names to a file"
)

# The agent will:
# 1. Navigate to GitHub
# 2. Extract data from the page
# 3. Use execute_shell_command() to save results:
#    execute_shell_command("echo 'library1\nlibrary2...' > top_libraries.txt")
```

### Form-Based Research

```python
response = root_agent.query(
    "Search for 'machine learning' on arXiv and get the latest papers"
)

# The agent will:
# 1. Navigate to arxiv.org
# 2. Use browser_get_elements() to find the search box index
# 3. Use browser_fill_form() to enter the search query
# 4. Use browser_click() to submit the form
# 5. Extract and summarize results
```

## Comparison: Before vs After

### Before (MCP HTTP approach)
```python
# Manual HTTP requests
def browser_navigate(url: str) -> str:
    response = requests.post(
        f"{MCP_BASE_URL}/v1/mcp/browser/tools/browser_navigate",
        params={"session_id": MCP_SESSION_ID},
        json={"url": url}
    )
    result = response.json()
    return process_result(result)
```

### After (Sandbox SDK approach)
```python
# Clean SDK usage
sandbox = Sandbox(base_url=SANDBOX_BASE_URL, session_id=SANDBOX_SESSION_ID)

def browser_navigate(url: str) -> str:
    result = sandbox.browser.navigate(url=url)
    return str(result.data)
```

**Benefits:**
✅ Cleaner, more Pythonic code
✅ Type safety with SDK
✅ No manual HTTP handling
✅ Consistent with LangChain pattern
✅ Easier to test and maintain

## Sandbox Client Methods

The `sandbox` client provides access to multiple services:

### Browser Service
- `sandbox.browser.navigate(url)`
- `sandbox.browser.get_text()`
- `sandbox.browser.get_markdown()`
- `sandbox.browser.get_elements()`
- `sandbox.browser.click(index)`
- `sandbox.browser.fill(index/selector, value)`
- `sandbox.browser.scroll(amount)`
- `sandbox.browser.screenshot(full_page)`

### Shell Service
- `sandbox.shell.exec_command(command)`
- Returns object with `.data.output` containing command output

### File Service (available but not exposed as tools yet)
- `sandbox.file.read(path)`
- `sandbox.file.write(path, content)`
- `sandbox.file.list(path)`
- `sandbox.file.search(pattern)`

### Jupyter Service (available but not exposed as tools yet)
- `sandbox.jupyter.execute(code)`
- For running Python/notebook code

## Troubleshooting

### Import Errors
```
ModuleNotFoundError: No module named 'agent_sandbox'
```

**Solution:** Install the agent-sandbox package:
```bash
pip install agent-sandbox
# or
uv sync
```

### Connection Issues
```
Error connecting to sandbox
```

**Solution:** Verify the sandbox is running:
```bash
curl http://localhost:8080/v1/mcp/servers?session_id=YOUR_SESSION_ID
```

### Invalid Session
```
Bad Request: No valid session ID provided
```

**Solution:** Check your session ID:
1. Get a valid session ID from the sandbox
2. Set the environment variable: `export SANDBOX_SESSION_ID="your-session-id"`
3. Or pass it when creating the Sandbox client

## Adding More Tools

To add more sandbox capabilities as agent tools:

```python
# 1. Define a wrapper function
def read_file(path: str) -> str:
    """Read a file from the sandbox filesystem."""
    result = sandbox.file.read(path=path)
    return str(result.data)

# 2. Add to agent tools list
root_agent = Agent(
    name="research_agent",
    tools=[
        # ... existing tools ...
        read_file,  # Add your new tool
    ],
)
```

## Development

### Running Tests

```bash
pytest tests/
```

### Local Development

```bash
# Start the sandbox
# (follow sandbox documentation)

# Set environment variables
export SANDBOX_SESSION_ID="your-session-id"

# Run the agent server
python app/server.py
```

## References

- [AIO Sandbox Documentation](https://github.com/your-sandbox-repo)
- [agent-sandbox Python SDK](https://github.com/your-sdk-repo)
- [Google ADK Documentation](https://github.com/google/adk)
