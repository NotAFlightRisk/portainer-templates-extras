Webmail for reading and sending mail from your own IMAP and SMTP server in the browser, with folders, search, threads, Sieve filters, PGP and more than one account per login.

Open `http://<your-host>:8889/?admin` first and log in as `admin`. Its password is made on first start and saved in the folder, so open the container's console and run `cat /var/lib/snappymail/_data_/_default_/admin_password.txt` to read it, then change it from the warning at the top of the admin panel.

Under Domains, add your mail domain with its IMAP and SMTP servers, as out of the box the only domains it knows (Gmail, Outlook and the like) are switched off. Then everyone logs in at `http://<your-host>:8889` with their own email address and mail password.

Settings and the admin password live in the `snappymail-snappymail` folder, while the mail itself stays on your mail server. Mail passwords go through it, so put it behind a reverse proxy with HTTPS if it's reachable from outside your network.

Docs: https://github.com/the-djmaze/snappymail/wiki
