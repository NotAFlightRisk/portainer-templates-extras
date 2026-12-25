Visual builder for AI agents and workflows: drag together models, prompts, tools, vector stores and MCP servers on a canvas, chat with the result in a playground, then call it as an API or serve it as an MCP server.

The first start takes a couple of minutes, then open `http://<your-host>:7860` and sign in as `langflow` with your admin password. Changing `LANGFLOW_ADMIN_PASSWORD` later does nothing.

Add your AI provider's key under Settings --> Model Providers (Ollama works too). The sign-up link makes accounts that stay locked until an admin switches them on, and the open-source version only does that through its API, so treat it as a one-person app. Any account can run its own Python on the server, so only switch on people you trust.

Langflow sends anonymous usage stats to its makers. To stop it, add `LANGFLOW_TELEMETRY_OFF` set to `true` to its settings and redeploy. Uploaded files and its generated keys live in the `langflow-data` folder, your flows and settings in `postgres-data`.

Docs: https://docs.langflow.org/deployment-docker
