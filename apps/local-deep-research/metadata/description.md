AI research assistant that searches, reads the sources and writes you a cited report, using whichever model you point it at, like a local Ollama or an OpenAI key. Brings its own SearXNG, so no search API key.

It's a big image (about 1 GB to download and 3 GB on disk), so the first start takes a while. Then open `http://<your-host>:5050` and make an account. There's no password reset: each account has its own database, encrypted with its password, so a lost password means a lost account. Anyone who can reach it can sign up, so once you're in, add `LOCAL_DEEP_RESEARCH_SIGNUPS` set to `false` to its settings and update it.

It doesn't come with a model. Under Settings, pick a provider: Ollama or LM Studio on your network (like `http://192.168.1.20:11434`) or on this machine (`http://host.docker.internal:11434`), any OpenAI-compatible endpoint, or a key for OpenAI, Anthropic, Gemini, OpenRouter and others. Each account keeps its own settings and keys. Web searches go through the SearXNG that comes with it, so there's no search key to get.

Accounts, reports and settings all live in the `ldr-data` folder.

Docs: https://github.com/LearningCircuit/local-deep-research/tree/main/docs
