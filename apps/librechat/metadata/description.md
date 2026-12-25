Self-hosted AI chat for OpenAI, Claude, Gemini and local models in one place, with an account for everyone in the house or team, agents, MCP tools, scheduled chats, image uploads and shared prompts.

Open `http://<your-host>:3070` and sign up straight away, since the first account is the admin. Then close sign-ups by adding `LIBRECHAT_SIGNUPS` set to `false` to its settings and updating it.

Everyone can use their own API key, from the cog next to each provider in the model menu. To share one key with everybody, add `LIBRECHAT_OPENAI_KEY`, `LIBRECHAT_ANTHROPIC_KEY` or `LIBRECHAT_GOOGLE_KEY` instead. For Ollama, LM Studio or similar in place of OpenAI, set `LIBRECHAT_OPENAI_ENDPOINT` to its address, like `http://192.168.1.20:11434/v1`, and `LIBRECHAT_OPENAI_KEY` to any word if it doesn't need a key.

Chats live in MongoDB (the `mongodb-data` folder) and pictures in `librechat-images`. The keys that encrypt logins and saved API keys are made on first start and kept in `librechat-data`, so back that up too.

MongoDB needs a processor with AVX, or ARMv8.2 on ARM, so a Raspberry Pi 4 won't run it. Searching inside documents and old chats needs extra services, so both are left out. The microphone only works over HTTPS.

Docs: https://www.librechat.ai/docs
