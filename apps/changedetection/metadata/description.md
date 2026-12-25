Watches web pages and tells you when something on them changes, like a price, a restock or a bit of news. Shows you what's different, can watch just one part of a page, and sends alerts to email, Discord, Telegram, ntfy and lots more.

Open `http://<your-host>:5400` and set a password under Settings --> General before anything else, as anyone can get in until you do. It starts with a couple of example pages, which you can delete.

Pages get read with a plain request, which is quick, but some of them come up empty or incomplete since they're built with JavaScript. For those, edit the page and pick Playwright Chromium under Request, which uses the `chrome` container.

It can't open pages or send alerts on your own network unless you let it, which is `CHANGEDETECTION_LAN` in its settings. Set a password first, since anyone who can use it could then read things on your network through it.

Everything's in the `changedetection-data` folder, and it works fine over plain http.

Docs: https://github.com/dgtlmoon/changedetection.io/wiki
