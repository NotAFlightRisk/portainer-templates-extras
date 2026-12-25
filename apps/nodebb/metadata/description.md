Forum software with a modern feel: categories, topics and replies that update live, chat, notifications, groups, Markdown with image uploads, and a plugin and theme library.

Open `http://<your-host>:4567` straight away, as whoever finishes the installer first makes the admin account. The database is already sorted, so it only asks for the address and an admin login. Keep the address it fills in as the one you'll always open it on, since NodeBB builds its links from it. If you ever need to change it, it's the `url` in `config.json` in the `nodebb-config` folder.

Installing takes two or three minutes while it builds, then the forum appears, and updating to a new version takes a minute or two as well.

Anyone who can reach it can read the forum. Sign-ups are open (change that under Admin --> Settings --> Users), and a new member's first posts wait in the post queue until you approve them. Nothing gets emailed until you set up SMTP under Admin --> Settings --> Email, so new members get told to confirm an address and the email never comes, but they can post and chat without it.

Browser push notifications need HTTPS. Federation with Mastodon and friends (Admin --> Federation) is on by default, but needs a public HTTPS address to do anything. Plugins you install from the admin panel live in `nodebb-modules`, uploads in `nodebb-uploads`, and posts and users in `db-data`.

Docs: https://docs.nodebb.org
