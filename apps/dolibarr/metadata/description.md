ERP and CRM for small businesses and freelancers: contacts, quotes, orders, invoices and payments, stock, projects, expense reports, HR and accounting. You switch on just the parts you need.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The first start takes a few minutes while it fills the database, so the page won't load straight away. Then open `http://<your-host>:8480` and log in as `admin` with your password. It sends you to Setup first: add your company's name, country and currency (it starts in euros), then switch on the modules you want under Setup --> Modules. There are no sign-ups, you add everyone else under Users & Groups.

Put the address you'll actually type in the browser in the address field too, since shared document links and links in emails use it, and they point at `localhost` until you do. To change it later, edit the address in its settings and redeploy.

To update, redeploy with the image re-pulled: it backs up the database into the documents folder and upgrades it on start. The first time the home page loads after an install or update, your browser sends Dolibarr an anonymous ping (a hashed id, versions, database type and country). Uploads, generated PDFs and backups live in the `dolibarr-documents` folder, add-on modules in `dolibarr-custom`, everything else in `db-data`.

Docs: https://wiki.dolibarr.org
