Turns a database into something that looks and works like a spreadsheet, a lot like Airtable. Has grid, kanban, calendar and gallery views, forms, dashboards, automations and an API, and can sit on top of a database you've already got.

Open `http://<your-host>:8370` and make your account, which will be the admin. Sign-ups stay open after that, so unless you want that, open the admin panel from the menu under your name, go to Settings and tick Allow signup only using invite url.

Your tables are kept in SQLite, in the `nocodb-data` folder, along with anything you upload. You can connect a Postgres or MySQL database of your own too. If it's on your own network, then pick Yes for that when you deploy it, or NocoDB will refuse to connect.

To send emails, like invites and password resets, it needs to know its own address. So add `NOCODB_URL` to its settings, like `https://nocodb.example.com`, then set up email under Setup in the admin panel.

It sends anonymous usage stats and error reports to its developers. Add `NOCODB_TELEMETRY_OFF`, set to `true`, to stop that. It works fine over plain http, and takes about 1 GB of memory.

Docs: https://nocodb.com/docs/self-hosting
