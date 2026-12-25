Chat frontend for LLMs, built for character roleplay and long-running stories: character cards, group chats, lorebooks, prompt presets and extensions, with OpenAI, Claude, Gemini, OpenRouter, Ollama, KoboldCpp and plenty more as the backend.

Open `http://<your-host>:8030`, and your browser will pop up a login box for the username and password.

It does nothing until it's connected to a model: click the plug icon at the top (API Connections), pick Chat Completion for OpenAI, Claude, Gemini or OpenRouter, or Text Completion for something like KoboldCpp or Ollama, and paste in the key or the address. A model on your own machine needs its LAN address, like `http://192.168.1.20:11434`, since `localhost` is the container itself. API keys are saved on the server in plain text.

Characters, chats, settings and backups live in the `sillytavern-data` folder, extensions installed for everyone in `sillytavern-extensions`, and `config.yaml` in `sillytavern-config`, though the login set here always wins over that file. To change the password, edit it in its settings and redeploy. Put it behind HTTPS before it goes anywhere near the internet, since basic auth sends the password with every request.

Docs: https://docs.sillytavern.app
