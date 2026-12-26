Recipe manager and meal planner for the whole household. Paste a link and it saves just the recipe, and it can put the ingredients on a shopping list. Has cookbooks, a weekly meal plan, and separate households that can share recipes.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:9925` and log in as `changeme@example.com` with the password `MyPassword`. The login page shows those to everyone, so do it straight after deploying. It then asks for your own username, email and password, and the old ones stop working. It'll offer to add an AI provider too, but that's only for extras like reading recipes from photos, so you can skip it.

Nobody can sign up on their own. To add someone, click on your name, then Get Invite Link, and send them the link.

It can't load recipes from your own network, or send webhooks to it. To allow that, add `MEALIE_LAN_HOSTS` to its settings, with names or addresses like `nas.local,192.168.1.0/24`.

To send invites and password resets by email, add `SMTP_HOST` and `SMTP_FROM_EMAIL` the same way, along with `SMTP_USER` and `SMTP_PASSWORD` if your mail server needs a login. It uses port 587, so for port 465 set `SMTP_PORT` to `465` and `SMTP_AUTH_STRATEGY` to `SSL`.

Everything's in the `mealie-data` folder. It works over plain http, but it can only keep your screen on while you cook if it's on HTTPS. The Site Settings page checks GitHub for new versions.

Docs: https://docs.mealie.io/documentation/getting-started/installation/installation-checklist/
