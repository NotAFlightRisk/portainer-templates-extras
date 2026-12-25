Personal finance app for logging what you spend and earn across accounts and currencies, with receipt photos, scheduled transactions and charts. Imports bank statement files, GnuCash and Firefly III, and installs on a phone like an app.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Put the address you'll actually type in the browser in the address field, or receipt photos won't load. Then open `http://<your-host>:8100` and create an account. Tick Use Preset Transaction Categories on the second step, or you start with none. Every account gets its own separate books, but sign-ups stay open, so once you've made yours add `EZBOOKKEEPING_SIGNUPS` = `false` to its settings and update the stack. Exchange rates come from the European Central Bank, and maps load from OpenStreetMap. Everything lives in Postgres, in the `postgres-data` volume, with receipt photos and avatars in `ezbookkeeping-storage`.

Docs: https://ezbookkeeping.mayswind.net
