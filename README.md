# Big Pie Games — Last30Days MCP Plugin

A private ChatGPT plugin adapter scaffold for researching recent conversations and trends relevant to Big Pie Games' X growth workflow.

## Status

This repository contains the initial adapter scaffold. The backend still needs deployment and configuration before the MCP plugin can be connected to ChatGPT. The upstream Last30Days engine is fetched during the Docker build; it has not yet been validated in a deployed environment.

## Next steps

1. Configure `MCP_AUTH_TOKEN` as a deployment secret.
2. Deploy the backend using the included Docker configuration.
3. Set the deployed `/mcp` endpoint in `plugin/mcp.json`.
4. Install the plugin package in ChatGPT and test `plugin_status`, `diagnose_sources`, and `research_topic`.

See the project files for setup instructions and the upstream license.