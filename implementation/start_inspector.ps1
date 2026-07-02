$ErrorActionPreference = "Stop"

$env:NPM_CONFIG_CACHE = "$PWD\.npm-cache"
if (-not (Test-Path -Path ".npm-cache")) {
    New-Item -ItemType Directory -Force -Path ".npm-cache" | Out-Null
}

$pythonPath = (Get-Command python).Source
$serverScript = "$PWD\mcp_server.py"

Write-Host "Starting MCP Inspector with server: $serverScript"
Write-Host "Using Python: $pythonPath"

npx -y @modelcontextprotocol/inspector $pythonPath $serverScript
