Push notification server that you send to with a plain web request, so it works from any script, cron job or app. Has apps for Android and iPhone, a web app, attachments, buttons, priorities and scheduled messages.

Open `http://<your-host>:8440` and log in as `admin`, with the password you set. In the phone app, add this address as the default server in the settings, then log in there too. Anything you send to `http://<your-host>:8440/backups` goes to everyone who's subscribed to `backups`, and you can call that part whatever you like.

Nobody can read or send anything without logging in, unless you change that when you deploy it. There's no page for adding people, so run `ntfy user add sam` in the container's console, then `ntfy access sam backups read-write` to let them use a topic.

Attachments only work once you've filled in the address. For notifications to arrive straight away on an iPhone, you also need to add `NTFY_UPSTREAM_BASE_URL` to its settings, set to `https://ntfy.sh`. That server then gets told that there's a new message, but not what's in it.

Browsers only show notifications over HTTPS, but the phone apps are fine without it. If it's behind a proxy, set `NTFY_BEHIND_PROXY` to `true`. Messages are kept for 12 hours and attachments for 3, in the `ntfy-data` folder.

Docs: https://docs.ntfy.sh/config
