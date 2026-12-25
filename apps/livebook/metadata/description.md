Interactive Elixir notebooks saved as plain Markdown, with charts, tables, maps and forms built in, plus a way to turn a notebook into a small web app. Pulls in any Hex package from inside a notebook.

Open `http://<your-host>:8590` and log in. Charts and widgets load from port **8591** on the same host, so keep that one open too - it's fixed, and changing it breaks every output. Notebooks save to the `livebook-notebooks` folder (`/data` in the file picker), and settings live in `livebook-config`. Packages you pull in with `Mix.install` download again after an update, which is normal. Whoever logs in can run any code on the server, so keep it off the open internet unless it's behind HTTPS.

Docs: https://hexdocs.pm/livebook
