Search engine for your own browsing history, formerly Hister. A browser extension sends every page you visit to it, and you search the full text of everything you've read, with previews, rules for what gets kept and an MCP server for AI tools.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you type in the browser, like `http://192.168.1.20:4433`, with the same port as the host port field. Get it wrong and the page still loads, but search just says "Cannot connect to Nogon", so fix the address and update the stack. Then open it and sign in with the token as the password.

To fill it, install the Nogon extension for [Firefox](https://addons.mozilla.org/en-US/firefox/addon/nogon/) or [Chrome](https://chromewebstore.google.com/detail/nogon/cciilamhchpmbdnniabclekddabkifhb) and give it the same address and token. Pages are only indexed from then on, and importing your old history is done with the `nogon import browser` command.

Everything, the index and settings included, lives in the `nogon-data` folder.

Docs: https://nogon.eu/docs
