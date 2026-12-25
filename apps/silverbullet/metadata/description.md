Notes app for Markdown pages you can program, with two-way links, tasks, queries over everything you've written and Lua scripting for your own commands and widgets.

Open `http://<your-host>:3300` and the setup wizard asks for an admin account, then your first space (at `/notes` by default). There's no setup code, so whoever gets there first owns the server - do it straight after deploying, and from the address you'll actually use, since the admin dashboard always sends you back there (change it under Admin --> Server).

Over plain http on anything but localhost it runs online-only, so no offline use, local encryption or single sign-on. Put it behind an HTTPS proxy to get those back.

Accounts, settings and every page (as plain Markdown files) live in the `silverbullet-data` folder. This is the slim image, so if you want the Runtime API, which needs Chromium, add `SILVERBULLET_TAG` = `latest` to its settings and update the stack.

Docs: https://docs.silverbullet.md/Install
