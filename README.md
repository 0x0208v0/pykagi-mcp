# pykagi-mcp

A Python MCP server around the [`pykagi-ken` package](https://github.com/0x0208v0/pykagi-ken), providing access to Kagi.com services using Kagi session tokens:

- **Search**: Searches Kagi with concurrent query processing
- **Summarizer**: Uses Kagi's Summarizer to create summaries from URLs or text content

Unlike the official Kagi API which requires API access, this MCP server uses your existing Kagi session to access both search and summarization features.

This is a Python port of [czottmann/kagi-ken-mcp](https://github.com/czottmann/kagi-ken-mcp), maintaining full compatibility with the original tool interface.

_"Kagi-ken"_ is a portmanteau of _"Kagi"_ (the service) and _"token"_.


## Why?

The [Kagi API](https://help.kagi.com/kagi/api/overview.html) requires a separate API key, which are invite-only at the moment. If you already have a Kagi subscription but no API access, yet want to programmatically access Kagi's services from LLMs or agents like Claude, this MCP server provides an alternative.


## Features

- **Search**: Fetch web results using Kagi Search with concurrent query processing
- **Summarization**: Summarize content from URLs with customizable output types and languages
- **FastMCP Framework**: Built with FastMCP for modern Python MCP server development
- **Pydantic Settings**: Centralized configuration management with environment variable support

The server supports two methods for using your Kagi session token (see [Installation](#installation)), in this order:

1. `KAGI_SESSION_TOKEN` environment variable (from `.env` file or system environment)
2. Pydantic settings configuration

It includes comprehensive error handling:

- Connection timeouts and retries
- Invalid input validation
- Environment variable validation
- Graceful error formatting


## Installation

Python 3.13+ is required.

### 1. Get Kagi Session Token

1. Visit [Kagi Settings](https://kagi.com/settings/user_details) in your browser
2. Open DevTools (F12) → Application → Cookies → `kagi.com`
3. Copy the value of the `kagi_session` cookie
4. Use that value as your session token

> [!WARNING]
> **Security Note**: Keep your session token private. It provides access to your Kagi account.

### 2.a. Add MCP server to Claude Desktop

Add pykagi-mcp to your `claude_desktop_config.json` which you can open from the Claude Desktop app via Settings → Developer → Local MCP Servers → Edit Config.

#### Option 1: Using environment variable (recommended)
```json
{
  "mcpServers": {
    "pykagi-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/YOUR_USERNAME/pykagi-mcp.git", "pykagi-mcp", "stdio"],
      "env": {
        "KAGI_SESSION_TOKEN": "YOUR_SESSION_TOKEN_HERE"
      }
    }
  }
}
```

#### Option 2: Local installation
```bash
# Clone and install
git clone https://github.com/YOUR_USERNAME/pykagi-mcp.git
cd pykagi-mcp
uv sync

# Create .env file
echo "KAGI_SESSION_TOKEN=your_token_here" > .env
```

Then configure Claude Desktop:
```json
{
  "mcpServers": {
    "pykagi-mcp": {
      "command": "uv",
      "args": ["--directory", "/path/to/pykagi-mcp", "run", "pykagi-mcp", "stdio"]
    }
  }
}
```

#### Post-install

[Disable Claude Desktop's built-in websearch](https://github.com/czottmann/kagi-ken-mcp/blob/main/assets/claude-desktop-disable-websearch.png) so it'll use this MCP server. And maybe add this to your "Personal preferences" (i.e., system prompt) in Settings:

```
For web searches, use pykagi-mcp MCP server's `kagi_search_fetch` tool.
For summarizing a URL, use the pykagi-mcp MCP server's `kagi_summarizer` tool.
```

### 2.b. Add MCP server to Claude Code

#### Using environment variable

```bash
claude mcp add pykagi-mcp \
  --scope user \
  --env KAGI_SESSION_TOKEN="YOUR_SESSION_TOKEN_HERE" -- \
  uvx --from git+https://github.com/YOUR_USERNAME/pykagi-mcp.git pykagi-mcp stdio
```

#### Post-install

Disable Claude Code's built-in web search (optional) by setting the permission in the relevant `.claude/settings*.json` file:

```json
{
  "permissions": {
    "deny": [
      "WebSearch"
    ],
    "allow": [
      "mcp__pykagi-mcp__kagi_search_fetch",
      "mcp__pykagi-mcp__kagi_summarizer"
    ]
  }
}
```


## Usage: Pose query that requires use of a tool

e.g. _"Who was time's 2024 person of the year?"_ for search, or _"summarize this video: https://www.youtube.com/watch?v=sczwaYyaevY"_ for summarizer.


## Tools

### `kagi_search_fetch`
Fetch web results based on one or more queries using the Kagi Search API. Results are numbered continuously for easy reference.

**Parameters:**
- `queries` (array of strings, required): One or more search queries
- `limit` (integer, optional): Maximum results per query (default: 10, min: 1, max: 50)

**Example:**
```json
{
  "queries": ["Python MCP server", "FastMCP framework"],
  "limit": 5
}
```

### `kagi_summarizer`
Summarize content from URLs using the Kagi Summarizer API. Supports various document types including webpages, videos, and audio.

**Parameters:**
- `url` (string, required): URL to summarize
- `summary_type` (enum, optional): `"summary"` for paragraph prose or `"takeaway"` for bullet points (default: `"summary"`)
- `target_language` (string, optional): Language code (e.g., `"EN"` for English, default: `"EN"`)

**Example:**
```json
{
  "url": "https://example.com/article",
  "summary_type": "takeaway",
  "target_language": "EN"
}
```


## Development

### Project Structure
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
├── README.md                 # This file
└── AGENTS.md                 # Agent guidance
```

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/pykagi-mcp.git
   cd pykagi-mcp
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your KAGI_SESSION_TOKEN
   ```

### Running in Development Mode

```bash
# Run stdio server (for Claude Desktop)
uv run pykagi-mcp stdio

# Run HTTP server
uv run pykagi-mcp run-mcp --host localhost --port 8000

# Run FastAPI app
uv run pykagi-mcp run-app --host localhost --port 8000
```

### Debugging

Use the MCP Inspector to debug:
```bash
npx @modelcontextprotocol/inspector uv run pykagi-mcp stdio
```

Then access the inspector at `http://localhost:5173`. Add your `KAGI_SESSION_TOKEN` in the environment variables section of the inspector.

### Verification

```bash
# Test imports
uv run python -c "from pykagi_mcp import mcp, kagi_search_fetch, kagi_summarizer; print('✓ Import successful')"

# Check settings
uv run python -c "from pykagi_mcp.settings import settings; print(settings.model_dump())"
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Verify with the MCP Inspector
5. Submit a pull request


## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# Kagi API configuration (required)
KAGI_SESSION_TOKEN=your_token_here

# Logging configuration (optional)
LOGGING_LEVEL=DEBUG
LOGGING_FORMAT=[%(asctime)s] {%(filename)s:%(lineno)d} %(levelname)s - %(message)s

# Database configuration (optional)
SQLALCHEMY_ECHO=false
SQLALCHEMY_DATABASE_URI=sqlite+aiosqlite:///db.sqlite3

# Security configuration (optional)
SECRET_KEY=PYKAGI_MCP
PERMANENT_SESSION_LIFETIME_MINUTES=10
ALGORITHM=HS256
```

### Custom Environment File

You can specify a custom environment file using the `PYKAGI_MCP_ENV` environment variable:

```bash
export PYKAGI_MCP_ENV=/path/to/custom.env
uv run pykagi-mcp stdio
```


## Related Projects

- [czottmann/kagi-ken-mcp](https://github.com/czottmann/kagi-ken-mcp) - Original Node.js implementation
- [0x0208v0/pykagi-ken](https://github.com/0x0208v0/pykagi-ken) - Python Kagi client library
- [czottmann/kagi-ken](https://github.com/czottmann/kagi-ken) - Unofficial session token-based Kagi client, Node
- [czottmann/kagi-ken-cli](https://github.com/czottmann/kagi-ken-cli) - Unofficial Node session token-based CLI tool
- [Official Kagi MCP Server](https://github.com/kagisearch/kagimcp) - Python (API key-based)
- [Model Context Protocol](https://modelcontextprotocol.io/)


## License

[Add your license here]


## Author

This project is a Python port of [czottmann/kagi-ken-mcp](https://github.com/czottmann/kagi-ken-mcp) by Carlo Zottmann.

This project is neither affiliated with nor endorsed by Kagi. We're just happy customers.


## Acknowledgments

- Original kagi-ken-mcp by [Carlo Zottmann](https://github.com/czottmann)
- [pykagi-ken](https://github.com/0x0208v0/pykagi-ken) library
- [FastMCP](https://github.com/jlowin/fastmcp) framework
- [Model Context Protocol](https://modelcontextprotocol.io/) by Anthropic
