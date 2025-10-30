# AGENTS.md

This file provides guidance to LLM agents when working with code in this repository.

## Common Commands

### Development
```bash
uv sync              # Install dependencies
uv run pykagi-mcp    # Run the MCP server (default: stdio mode)
uv run python -m pykagi_mcp.cli run-mcp  # Run MCP HTTP server
```

### Debugging
```bash
# Test imports
uv run python -c "from pykagi_mcp import mcp, kagi_search_fetch, kagi_summarizer; print('✓ Import successful')"

# Check settings
uv run python -c "from pykagi_mcp.settings import settings; print(settings.model_dump())"

# Run with MCP Inspector (if available)
npx @modelcontextprotocol/inspector uv run pykagi-mcp stdio
```

## Architecture Overview

This is a **Model Context Protocol (MCP) server** that provides Kagi search and summarization tools to Claude Desktop/Code. The server acts as a bridge between Claude and the `pykagi-ken` package for accessing Kagi's APIs.

This project is a Python port of [czottmann/kagi-ken-mcp](https://github.com/czottmann/kagi-ken-mcp), maintaining full compatibility with the original tool interface.

### Core Architecture Pattern

**MCP Server Structure**: The main server (`pykagi_mcp/mcp_server.py`) uses `fastmcp` to create an MCP server that registers tools and handles communication via stdio transport.

**Tool-Based Architecture**: Each capability is implemented as a separate MCP tool:
- `kagi_search_fetch` - Multi-query concurrent search
- `kagi_summarizer` - URL/content summarization

**Token Resolution System**: Authentication uses centralized settings with priority-based token resolution:
1. `KAGI_SESSION_TOKEN` environment variable (via `.env` file or system env)
2. Settings loaded via `pydantic-settings` from `pykagi_mcp/settings.py`

### Key Components

**`pykagi_mcp/mcp_server.py`** - Main MCP server implementation that:
- Creates FastMCP instance with server name "pykagi-mcp"
- Registers tools with Pydantic models for input validation
- Implements async tool handlers that call `pykagi-ken` functions
- Returns MCP-compliant response format with `content` field

**`pykagi_mcp/settings.py`** - Centralized configuration management:
- Uses `pydantic-settings` for environment variable and `.env` file support
- Defines `KAGI_SESSION_TOKEN` configuration
- Provides `settings` singleton for application-wide access
- Supports custom env file via `PYKAGI_MCP_ENV` environment variable

**`pykagi_mcp/server.py`** - CLI server implementation:
- Provides `stdio` command for Claude Desktop/Code integration
- Uses official `mcp` SDK for stdio transport
- Wraps tools from `mcp_server.py` for compatibility

**`pykagi_mcp/app.py`** - FastAPI application:
- Mounts MCP HTTP endpoints for different transports (http, streamable-http, sse)
- Provides web interface for MCP server
- Manages application lifecycle

**`pykagi_mcp/cli.py`** - Command-line interface:
- `run-mcp` - Run MCP HTTP server
- `run-app` - Run FastAPI application
- Entry point: `pykagi-mcp` command

### Critical Implementation Details

**Pydantic Models**: Tool inputs and outputs use Pydantic `BaseModel` with `Field` for validation:
```python
class SearchResponse(BaseModel):
    success: bool = Field(default=True, description="Whether the search was successful")
    content: str = Field(description="Formatted search results")
    error: str = Field(default="", description="Error message if search failed")
```

**FastMCP Decorators**: Tools are registered using `@mcp.tool()` decorator:
```python
@mcp.tool(
    name="kagi_search_fetch",
    description="Fetch web results based on one or more queries..."
)
async def kagi_search_fetch(
    queries: Annotated[list[str], Field(...)],
    limit: Annotated[int, Field(default=10, ge=1, le=50)] = 10,
) -> SearchResponse:
    # Implementation
```

**Concurrent Search Processing**: Search tool uses `asyncio.gather()` with `return_exceptions=True` to handle multiple queries concurrently, maintaining result order and partial success handling.

**Result Formatting Compatibility**: Output format precisely matches the official Node.js kagi-ken-mcp server to ensure tool interface compatibility across implementations:
- Numbered search results (1, 2, 3...)
- Format: `{number}. {title}\n   URL: {url}\n   {snippet}`
- Continuous numbering across multiple queries

**Settings Integration**: All configuration is centralized in `settings.py`:
- Token is accessed via `settings.KAGI_SESSION_TOKEN`
- No hardcoded `os.getenv()` calls in tool implementations
- Supports `.env` file for local development

## Dependencies

- `fastmcp>=2.13.0.2` - FastMCP framework for building MCP servers
- `pykagi-ken` - Kagi API client (GitHub dependency: `git+https://github.com/0x0208v0/pykagi-ken.git`)
- `pydantic-settings>=2.11.0` - Configuration management
- `fastapi>=0.120.1` - Web framework for HTTP endpoints
- `uvicorn-worker>=0.4.0` - ASGI server
- `click>=8.3.0` - CLI framework

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Kagi API configuration
# Get your session token from https://kagi.com (DevTools → Application → Cookies → kagi_session)
KAGI_SESSION_TOKEN=your_token_here

# Optional: Logging configuration
LOGGING_LEVEL=DEBUG

# Optional: Database configuration
SQLALCHEMY_DATABASE_URI=sqlite+aiosqlite:///db.sqlite3
```

### Token Resolution

The server automatically resolves the Kagi session token in this order:
1. `KAGI_SESSION_TOKEN` environment variable
2. `.env` file in project root
3. Custom env file specified by `PYKAGI_MCP_ENV` environment variable

Server provides clear error messages for missing or invalid tokens.

## Tool Interface Compatibility

This implementation maintains **100% compatibility** with the original Node.js kagi-ken-mcp server:

### `kagi_search_fetch`
- **Parameters**: Same as original
  - `queries` (array of strings): One or more search queries
  - `limit` (integer, optional): Maximum results per query (default: 10, max: 50)
- **Output Format**: Identical numbered result format
- **Behavior**: Concurrent query processing with same error handling

### `kagi_summarizer`
- **Parameters**: Same as original
  - `url` (string): URL to summarize
  - `summary_type` (enum): `"summary"` or `"takeaway"` (default: `"summary"`)
  - `target_language` (string, optional): Language code (default: `"EN"`)
- **Output Format**: Same summary text format
- **Behavior**: Same validation and error handling

## Project Structure

```
pykagi-mcp/
├── pykagi_mcp/
│   ├── __init__.py           # Package exports
│   ├── __version__.py        # Version info
│   ├── mcp_server.py         # Main MCP server with tools
│   ├── server.py             # Stdio server for Claude Desktop
│   ├── app.py                # FastAPI application
│   ├── cli.py                # Command-line interface
│   ├── settings.py           # Configuration management
│   └── utils.py              # Utility functions
├── pyproject.toml            # Project metadata and dependencies
├── uv.lock                   # Dependency lock file
├── .env.example              # Example environment variables
├── README.md                 # User documentation
└── AGENTS.md                 # This file
```

## Development Workflow

1. **Setup**: `uv sync` to install dependencies
2. **Configure**: Copy `.env.example` to `.env` and add your Kagi session token
3. **Verify**: Test imports to verify setup
4. **Develop**: Make changes to `pykagi_mcp/` modules
5. **Debug**: Test with MCP Inspector or Claude Desktop
6. **Format**: Use `ruff` or `black` for code formatting (if configured)

## Verification

```bash
# Test basic imports
uv run python -c "from pykagi_mcp import mcp; print(f'MCP server: {mcp.name}')"

# Test settings loading
uv run python -c "from pykagi_mcp.settings import settings; print(f'Token configured: {bool(settings.KAGI_SESSION_TOKEN)}')"
```

## Compatibility Notes

- **Python Version**: Requires Python 3.13+ (as specified in `pyproject.toml`)
- **MCP Protocol**: Compatible with MCP SDK version used by Claude Desktop/Code
- **Tool Interface**: 100% compatible with original Node.js kagi-ken-mcp
- **Output Format**: Matches official Kagi MCP server output format

