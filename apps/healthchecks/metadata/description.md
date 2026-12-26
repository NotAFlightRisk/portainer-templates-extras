Keeps an eye on cron jobs, backups and anything else that runs on a schedule. Each job visits its own link when it finishes, and if one goes quiet, you get a message by email, Slack, Discord, ntfy, a webhook and plenty more.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in your browser, with the `http://` or `https://` and the port if there is one, like `http://192.168.1.10:8570`. The links that your jobs visit are made from it, and it turns away anyone who comes in on another host name. So pick one that your other machines can reach, and not `localhost`.

Open `http://<your-host>:8570` and log in with your email (it's `admin@example.com` if you left that blank) and password. They're only used to make that account, so to change your password after that, go to Account --> Site Administration --> Change password. There's no sign-up page.

Add a check, then put its link at the end of your job, like `&& curl -fsS <link>`. Then pick where the alerts go under Integrations. Telegram and a few others need keys that aren't set up here.

It can't send any email until you give it a server to use, so until then there's no email alerts, login links or invites, and it can't send the codes that Account Settings asks for. To set one up, add `HEALTHCHECKS_SMTP_HOST`, `HEALTHCHECKS_SMTP_PORT`, `HEALTHCHECKS_SMTP_USERNAME`, `HEALTHCHECKS_SMTP_PASSWORD` and `HEALTHCHECKS_SMTP_FROM` to its settings.

It's all in the `healthchecks-data` folder, as one SQLite database. It works fine over plain http. If you put it behind a reverse proxy, make sure it sends `X-Forwarded-Proto`, or you won't be able to log in.

Docs: https://healthchecks.io/docs/self_hosted/
