# Database MCP Server

A Model Context Protocol (MCP) server built with FastMCP and SQLite, demonstrating how to expose database operations (`search`, `insert`, `aggregate`) and dynamic schema resources safely to MCP clients.

## Features

- **Tools**: `search`, `insert`, and `aggregate`.
- **Resources**: Exposes full database schema at `schema://database` and table-specific schema at `schema://table/{table_name}`.
- **Safety**: Validates table names, column names, and aggregation functions against an allowed list. Uses parameterized queries to prevent SQL injection.

## Setup Instructions

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```powershell
   pip install fastmcp pytest
   ```

3. **Initialize the SQLite database and seed data:**
   ```powershell
   python init_db.py
   ```

## Testing Steps

Run the automated tests using `pytest`:
```powershell
pytest tests/
```

To test manually using the MCP Inspector:
```powershell
.\start_inspector.ps1
```

## Client Configuration Examples

### Claude Code
Add to your `.mcp.json` (replace `/ABSOLUTE/PATH/...` with your actual paths):
```json
{
  "mcpServers": {
    "sqlite-lab": {
      "type": "stdio",
      "command": "python",
      "args": ["/ABSOLUTE/PATH/TO/implementation/mcp_server.py"],
      "env": {}
    }
  }
}
```

### Gemini CLI
Use the `gemini mcp add` command (replace paths with your absolute paths):
```bash
gemini mcp add sqlite-lab /ABSOLUTE/PATH/TO/python /ABSOLUTE/PATH/TO/implementation/mcp_server.py --description "SQLite lab FastMCP server" --timeout 10000
```
Then list and test:
```bash
gemini mcp list
gemini --allowed-mcp-server-names sqlite-lab --yolo -p "Use the sqlite-lab MCP server and show me the top 2 students by score."
```

### Codex
Add to `~/.codex/config.toml` (replace `/ABSOLUTE/PATH/...` with your actual paths):
```toml
[mcp_servers.sqlite_lab]
command = "python"
args = ["/ABSOLUTE/PATH/TO/implementation/mcp_server.py"]
```
