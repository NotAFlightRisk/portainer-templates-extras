Research notebook along the lines of NotebookLM: gather PDFs, web pages, videos and notes into notebooks, then chat with them, search them and turn them into summaries or podcasts, with OpenAI, Anthropic or a local Ollama.

Open `http://<your-host>:8502` and log in with the login password. There are no separate accounts, so everyone shares it.

It does nothing until it has a model: go to Manage --> Models, click Add Configuration on a provider (an OpenAI, Anthropic or Google key, or Ollama at your machine's LAN address, like `http://192.168.1.20:11434`, since `localhost` is the container itself), add its models with the Models button, then hit Auto-assign Defaults so it has a chat model and an embedding model. Keys are stored encrypted with your encryption key.

Everything goes through that one port, so a reverse proxy only needs to forward it. Uploaded files live in the `open-notebook-data` folder, and notebooks, notes and settings in SurrealDB (`surrealdb-data`). The server checks GitHub for new versions now and then.

Docs: https://www.open-notebook.ai
