Bookmark manager that's quick and tidy, with tags, search, notes, a read it later list and sharing between users. Has browser extensions for Firefox and Chrome, and imports and exports the same bookmarks file that browsers use.

Open `http://<your-host>:9290` and log in with your username (it's `admin` if you left that blank) and password. They're only read on the first start, so change the password under Settings --> General after that. If you change the username here later on, you'll get a second admin rather than a renamed one. Anyone else needs adding under Settings --> Admin --> Users.

There's an extension for Firefox and Chrome that saves the page you're on. It needs this address and an API token, and both that and the extension are under Settings --> Integrations.

It fills in titles and descriptions itself, but not for pages on your own network. For those, add `LINKDING_LAN_HOSTS` to its settings, with their names or addresses, like `nas.local,192.168.1.0/24`.

Everything's in the `linkding-data` folder. It works over plain http, and the settings page checks GitHub for new versions.

Docs: https://linkding.link/installation/
