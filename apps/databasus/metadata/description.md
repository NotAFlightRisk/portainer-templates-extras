Scheduled backups for PostgreSQL, MySQL, MariaDB, MongoDB and SQLite, encrypted and kept on local disk, S3, SFTP, a NAS and more, with one-click restores and alerts by email, Telegram, Slack or Discord.

Open `http://<your-host>:4005` and sign up straight away, since the first account runs the whole thing and sign-ups close after that. It then has you save a master key, so put that somewhere other than this server, because without it nobody can read your backups, you included.

To back up a database in another container, use your server's IP and the port it publishes. If it doesn't publish one, join the Databasus container to that container's network and use the container's name as the host (you'll need to join it again whenever you update the stack).

Local storage keeps the backups in the same folder as Databasus (`databasus-databasus-data`), so add S3, SFTP or a NAS under Storages if you want them to outlive the server. Your settings, the key and Databasus' own database are in that folder as well.

It runs fine over plain http, and the page checks GitHub for new releases. To reset a password, run `./main --new-password="NewPassword" --email="you@example.com"` in the container's console.

Docs: https://databasus.com/installation
