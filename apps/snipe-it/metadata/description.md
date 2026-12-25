IT asset manager for keeping track of laptops, licences, accessories and consumables: who has what, check-outs and check-ins, audits, maintenance, depreciation and asset tag labels.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:8300`: the port you're using, and no slash at the end. Snipe-IT builds every page, link and redirect from it, so if it's wrong the front page sends you off to that address instead, and any page you do reach has no styling and buttons that go nowhere. To fix it, change the address in its settings and redeploy.

Then open the address straight away, as whoever finishes the setup wizard first becomes the admin. There are no sign-ups, the admin adds everyone else under Users.

Nothing gets emailed until you add `SNIPEIT_MAIL_HOST`, `SNIPEIT_MAIL_USER`, `SNIPEIT_MAIL_PASSWORD` and `SNIPEIT_MAIL_FROM` (the address it sends from) to its settings and update the stack, plus `SNIPEIT_MAIL_PORT` if it isn't 587. Uploads and backups live in the `snipeit-data` folder, everything else in `db-data`.

Docs: https://snipe-it.readme.io/docs/docker
