Email archiver that keeps copying mail from your IMAP or Microsoft 365 accounts into one searchable archive, with attachments, folder sync, mbox and EML imports and exports, retention rules and several users.

Open `http://<your-host>:5005` and log in as `admin` with the admin password, and it'll ask you for a new one straight away. The admin password field only matters the first time, so changing it later does nothing.

Add your mail accounts under Mail Accounts, and it pulls in new mail every 15 minutes. The encryption key protects the passwords of those accounts, so keep a copy somewhere safe and never change it, or it can't log in to them any more.

Emails and attachments all live in the database, in the `mail-archiver-db` folder, and the keys that keep you logged in are in `mail-archiver-keys`. It has no HTTPS of its own, so put it behind a reverse proxy if it's reachable from outside your network. It checks GitHub for new versions and shows their release notes.

Docs: https://s1t5.github.io/mail-archiver/
