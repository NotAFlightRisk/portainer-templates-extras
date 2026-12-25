Private ChatGPT-style workspace for your own documents: upload files or scrape web pages, then chat with them using whichever model you like, from OpenAI or Anthropic keys to a local Ollama. Embeddings and the vector store run built in.

It's a big image (about 3.4 GB) and wants around 2 GB of RAM, so the first start takes a while. Then open `http://<your-host>:3001` and the setup asks for your AI provider: an OpenAI or Anthropic key, or the address of an Ollama or LM Studio server. Embeddings and the vector database run inside the container, so that's the only thing it needs from outside.

**Until you set a password, anyone who can reach it can use it**, your API keys included. Pick Just me and set one during setup, or My team for separate accounts, or do it later under Settings --> Security.

AnythingLLM sends anonymous usage stats to its makers, starting with a ping on the first boot. Switch that off under Settings --> Privacy & Data. Documents, chats, vectors and its settings (API keys and password included) all live in the `anythingllm-storage` folder, so they survive updates.

Docs: https://docs.anythingllm.com/installation-docker/overview
