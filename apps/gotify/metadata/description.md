Notification server for messages from your own scripts and apps, which show up straight away in the browser or on Android. Each app that sends gets its own token and icon, there's support for plugins, and it's one small container.

Open `http://<your-host>:8610` and log in with the username (it's `admin` if you left that blank) and password you set. They're only used to make that account, so change your password in Gotify's own settings after that.

To send something, make an app on the Apps page and copy its token, then run `curl "http://<your-host>:8610/message?token=<token>" -F "title=Hello" -F "message=It works"`. Plenty of other apps can send to Gotify by themselves, and they just need the address and a token.

There's an app for Android, but not for iPhone. Browsers only show notifications over HTTPS, and everything else works fine without it. Nobody can sign up by themselves, so add people on the Users page, or add `GOTIFY_SIGNUPS` to its settings, set to `true`.

It's all in the `gotify-data` folder, as one SQLite database plus any pictures and plugins.

Docs: https://gotify.net/docs/
