Document archive for receipts, contracts, payslips and all the other paperwork you need to keep: upload them, search their text (scans included), and tag them by hand or with rules, in separate organisations for home and work.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:1221`: the port you're using, and no slash at the end. Papra only accepts logins from that address, so if it's wrong the page still loads but signing up or logging in fails with _Invalid callbackURL_. To fix it, change the address in its settings and redeploy. The first account you make is the admin, and sign-ups stay open after that. To close them, add `PAPRA_SIGNUPS` set to `false` to its settings and redeploy. Documents and the database live in the `papra-data` volume.

Docs: https://docs.papra.app/self-hosting/configuration/
