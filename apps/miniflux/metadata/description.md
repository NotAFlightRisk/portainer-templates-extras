RSS reader that's all about the text. Fetches full articles, strips trackers, has filters, keyboard shortcuts and search, saves to apps like Wallabag and linkding, and works with phone apps that support Fever or Google Reader.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:8470` and log in with your username (it's `admin` if you left that blank) and password. They're only used to make that account, so change the password under Settings --> Authentication after that. If you change the username here later on, you'll get a second admin. There's no sign-up page, and you add other people under Settings --> Users.

Times are in UTC until you pick a time zone in the settings. It checks for new posts by itself, and you can bring your feeds from another reader with Feeds --> Import.

For a phone app, turn on Fever or Google Reader under Settings --> Integrations and pick a username and password for it there. Fill in the address too, or some of the pictures won't load in the app.

Feeds and other apps on your own network are blocked, unless you allow them when you deploy it. Read posts are removed after 60 days and unread ones after 180, but starred ones are kept. Everything's in the `miniflux-db` folder, and it works fine over plain http.

Docs: https://miniflux.app/docs/
