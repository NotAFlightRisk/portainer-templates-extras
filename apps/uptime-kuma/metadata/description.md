Uptime monitor that checks your websites, servers, ports, DNS records, databases and more, tells you when one goes down through any of 90-odd services, and makes public status pages.

Open `http://<your-host>:3301` and pick a database, then make your admin account. SQLite is the simple choice, and Embedded MariaDB is there for when you've got a lot to monitor. Both need no setting up. There's only the one account, but whoever opens it first gets to make it, so do that straight away.

In a monitor, `localhost` means the Uptime Kuma container, so use your server's IP to check something else that's running on it.

Everything's in the `uptime-kuma-data` folder. It works over plain http, and if you put it behind a proxy then that needs to allow WebSockets. It checks its own site for new versions every two days, unless you untick Show update if available under Settings --> About.

Docs: https://github.com/louislam/uptime-kuma/wiki
