Lightweight alternative to Sentry that works with the same SDKs. Collects your apps' errors, logs, traces and session replays, checks your sites are up, and alerts you when something breaks.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:8420` and log in with your email and password (the email is `admin@example.com` if you left it blank). They're only read on the first start, so after that you change the password under Settings --> Profile. There are no sign-ups, you invite people under Settings --> Members.

Make a project, then copy the DSN it gives you into the Sentry SDK in your app. The DSN has the address you filled in here, so if you left that blank it says `localhost`, and only apps running straight on the same machine can use it. You can change the address in its settings later on, then copy the DSN again.

Alerts go to email, Slack or a webhook, which you add under Settings --> Integrations. Webhooks can't go to anything on your own network until you add `RUSTRAK_LAN_ALERTS` to its settings, set to `on`, and redeploy.

Everything lives in the `rustrak-data` folder. The page checks the project's own site for new versions.

Docs: https://rustrak.dev/getting-started/installation
