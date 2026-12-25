RSS reader that collects your feeds and remembers what you've read. Has categories, filters, search, sharing and keyboard shortcuts, can scrape sites with no feed, and syncs with most of the RSS apps for phones and desktops.

Open `http://<your-host>:8340` and go through the setup. Leave the database on SQLite, then pick a username and password. That account's the admin, and whoever opens it first gets to make it, so do that straight away. Nobody can sign up after that, but you can add people under Manage users in the gear menu.

It checks your feeds for anything new twice an hour. To read them in an app on your phone, go to Authentication in the gear menu, tick Allow API access, then set an API password in your profile.

Feeds on your own network are blocked to start with. So if you've got something like RSSHub or RSS-Bridge there, go to System configuration in that same menu, and add its address and port to the internal host allowlist, like `192.168.1.20:1200`.

Your feeds and settings are in the `freshrss-data` folder, and any extensions you add go in `freshrss-extensions`. It works fine over plain http.

Docs: https://freshrss.github.io/FreshRSS/en/
