Machine translation server with a page for translating text and documents, plus a JSON API for other apps to call. Runs its own models, so nothing you translate leaves the box.

Open `http://<your-host>:5100`. The first start downloads models for the languages you listed, about 900 MB for the default four, so give it a minute or two before the page answers.

There are no accounts, so anyone who can reach it can use it and its API (reference at `/docs`). Keep it on your LAN, or see the docs for API keys and rate limits.

To add languages later, change the list and update the stack, and the new ones download on the next start. Each start also checks for model updates. The models live in the `libretranslate-models` folder. Codes: [supported languages](https://docs.libretranslate.com/guides/supported_languages/).

Docs: https://docs.libretranslate.com
