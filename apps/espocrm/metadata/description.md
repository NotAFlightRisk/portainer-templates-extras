CRM for keeping track of customers and sales: accounts, contacts, leads, opportunities, cases, meetings and calls, with a shared calendar, email inbox, reports and a no-code entity builder.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The first start takes a minute while it sets up the database. Then open `http://<your-host>:8680` and log in as `admin` with your password. There are no sign-ups, you add everyone else under Administration --> Users.

Put the address you'll actually type in the browser in the address field too, since links in emails and password resets use it, and they point at `localhost` until you do. It's set from the stack on every start, so to change it later edit the address in its settings and redeploy, rather than in Settings. Nothing gets emailed until you add an SMTP server under Administration --> Outbound Emails.

The `daemon` container runs the scheduled jobs (fetching email, reminders, clean-up), so leave it running. The Administration page shows a news panel from espocrm.com, which gets told your version and address, and a scheduled job asks espocrm.com for the latest version.

To update, redeploy with the image re-pulled and it upgrades the database on start. Uploads and settings live in the `espocrm-data` folder, extensions and customisations in `espocrm-custom` and `espocrm-client-custom`, and your records in `db-data`.

Docs: https://docs.espocrm.com
