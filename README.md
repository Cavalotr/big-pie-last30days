# Big Pie Last30Days

A ChatGPT-facing MCP service for the official Last30Days research engine, tailored for Big Pie Games' Roblox/X research workflow.

## What is included

- `server/`: a small Streamable HTTP MCP server exposing topic research and source diagnostics.
- `plugin/`: the private ChatGPT plugin manifest and workflow skill. Its `mcp.json.example` must be completed with the real deployed MCP URL before account installation.
- `Dockerfile` and `render.yaml`: deployment scaffolding for a Python 3.12 service.
- `research/`: reserved for research workflow assets.

This repository does **not** contain a copy of the upstream Last30Days engine. The Docker build fetches the upstream MIT-licensed repository at build time. Pin `LAST30DAYS_GIT_REF` to a reviewed tag or commit for production.

## Current integration boundary

This is a deployable first-stage adapter, not a live plugin yet. A remote HTTPS MCP endpoint must be deployed and verified, then its exact URL added to `plugin/mcp.json` (copy `mcp.json.example`). Until then, ChatGPT cannot call the backend.

## Requirements

- Python 3.12+
- Docker for deployment
- The upstream Last30Days setup/credentials required by the sources you want to use
- A deployed HTTPS endpoint for the ChatGPT plugin connection

## Run locally

```bash
cp .env.example .env
# Configure credentials in .env only; never commit it.
docker compose up --build
```

The MCP endpoint is exposed at `http://localhost:8000/mcp` for local testing. Set `MCP_AUTH_TOKEN` in the host secret manager; the remote MCP endpoint requires `Authorization: Bearer <token>`. For ChatGPT, deploy behind HTTPS and use the public `/mcp` URL.

## ChatGPT plugin setup after deployment

1. Deploy this service, set a strong `MCP_AUTH_TOKEN`, and verify `GET /health`.
2. Copy `plugin/mcp.json.example` to `plugin/mcp.json`.
3. Replace the placeholder URL with the verified HTTPS MCP endpoint.
4. Zip the contents of `plugin/` (not the parent repository) and upload that ZIP through Plugin Creator as a private plugin.
5. Verify the `research_topic` and `diagnose_sources` tools are visible and run a harmless test.

Do not install the plugin package before the real endpoint exists; a placeholder URL will not work.

## Tools in v1

- `research_topic(topic, depth)`: runs the upstream engine and returns the report as JSON.
- `diagnose_sources()`: returns the upstream engine's source-availability diagnostics.
- `plugin_status()`: reports adapter configuration without exposing credentials.

The server deliberately does not expose arbitrary shell commands or allow a caller to choose executable paths.

## Big Pie publishing boundary

Research results are for analysis and drafting. The integration does not publish or schedule posts automatically. Before a post is scheduled, the connected Buffer workflow should check recent published posts for duplicates and score the draft. Publication remains subject to explicit approval in the relevant request.

## Upstream project

- https://github.com/mvanhorn/last30days-skill
- Upstream license: MIT. See `UPSTREAM-LICENSE`.
