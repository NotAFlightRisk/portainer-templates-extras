IT asset management and service desk: keep track of computers, software, licences and contracts, and handle tickets, problems and changes with SLAs, a knowledge base and a self-service portal.

The first start takes a couple of minutes while it installs the database. Then open `http://<your-host>:9280` and log in as **glpi** with the password **glpi**.

It also makes **tech**, **normal** and **post-only** logins (passwords `tech`, `normal` and `postonly`), so until you change all four, anyone who can reach the page can log in, and the home page nags you until you do. Change yours under your name (top right) --> My settings --> Change password, and the others under Administration --> Users, or disable the ones you won't use. GLPI asks for your password again before pages like these.

The dashboard shows made-up sample numbers until you click Disable demonstration. Scheduled jobs (SLAs, reminders, fetching email) run inside the container. Before you turn on email, put the address you open it on in Setup --> General --> URL of the application, as links in emails point at localhost until you do.

Usage statistics are off. To update, redeploy with the image re-pulled and it upgrades the database on start. Settings, the encryption key, attachments and marketplace plugins live in the `glpi-data` folder and everything else in `glpi-db`, so back up both.

Docs: https://glpi-project.org/documentation/
