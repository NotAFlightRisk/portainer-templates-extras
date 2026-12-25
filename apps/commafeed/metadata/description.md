RSS reader in the style of Google Reader, with four layouts, keyboard shortcuts for nearly everything, rules that mark entries as read, OPML import and the Fever and Google Reader APIs for mobile apps.

Open `http://<your-host>:8082` and the first page creates the admin account. There's no setup code, so do it straight after deploying. Sign-ups are off, so the admin adds everyone else from the user menu --> Manage users.

It won't subscribe to feeds on private addresses, so for one on your own network add `COMMAFEED_BLOCK_LOCAL_ADDRESSES` = `false` to its settings and update the stack, but only if you trust everyone using it. Mobile apps log in with your username and an API key, which you make at the bottom of Settings --> Profile, where the Fever and Google Reader addresses are too.

Everything lives in an H2 database, in the `commafeed-data` folder.

Docs: https://athou.github.io/commafeed/documentation
