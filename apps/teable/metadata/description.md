Spreadsheet-style database in the vein of Airtable, built on Postgres: grid, kanban, calendar, gallery and form views, file attachments, formulas, real-time collaboration and an API.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The first start sets up the database and takes a couple of minutes, then open `http://<your-host>:3500`. The first account you sign up becomes the admin. Anyone who can reach it can sign up after that, so once you're in, switch off Allow creating new accounts under System Admin --> Instance settings. Set the address field to wherever you'll open it, or invite links will point at localhost.

Teable's image sends a small daily usage report to Teable (your instance ID, how many people are active, and a rough count of spaces and bases). To stop it, add `TEABLE_TELEMETRY_OFF` set to `true` to its settings and redeploy.

AI features and enterprise extras need a paid licence, everything else is free. Attachments live in the `teable-data` folder, logins in `teable-cache`, and your tables in `postgres-data`.

Docs: https://help.teable.ai/en/deploy/docker
