Project boards that update live for everyone on them. Has lists, cards, labels, due dates, checklists, comments, attachments and custom fields, and can send notifications to about 100 different services.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what's in your browser's address bar, with the `http://` or `https://` and the port if there is one, like `http://192.168.1.10:3050`. On any other address, it just spins forever once you've logged in.

Open `http://<your-host>:3050` and log in with your admin email (it's `admin@example.com` if you left that blank) and password. That account can't be edited inside PLANKA, so to change its password, change it here and redeploy. There's no sign-up page, and you add everyone else under Administration --> Users.

Everyone has to accept some terms the first time they log in. They're only an example, so don't worry about them unless you want to write your own.

Boards and accounts are in the `planka-db` folder, and attachments and pictures are in `planka-data`, so back up both. It works fine over plain http.

If you put it behind a reverse proxy, let websockets through, and add `PLANKA_TRUST_PROXY` to its settings, set to `true`. It's free for your own team, but you can't sell it as a service.

Docs: https://docs.planka.cloud/
