RSS feed maker for thousands of sites that don't have a feed of their own, like GitHub issues, news sites, forums and shops.

Open `http://<your-host>:1200` to check it's up, then add feeds to your reader as paths on it, like `/github/issue/DIYgod/RSSHub`. Every route is listed in the docs. There's no login, so set an access key if it faces the internet. Nothing to back up, feeds are cached in memory. Some routes need a browser, and for those add `RSSHUB_TAG` = `chromium-bundled` to its settings and update the stack.

Docs: https://docs.rsshub.app
