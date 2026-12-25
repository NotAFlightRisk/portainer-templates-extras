IP address management for keeping track of your networks: subnets, VLANs, VRFs and every address in them, with scans that find which hosts are alive, DNS lookups and an API.

The database password is its root password too, and phpIPAM's installer asks for it once. Open `http://<your-host>:9380` and the installer comes up: pick New phpipam installation --> Automatic database installation, enter `root` and your database password, click Install phpipam database, then Continue.

On the next page set the Admin password and the address you open it on (Site URL), then log in as **Admin**. Until that Admin password is set, anyone who can reach the page could set it for you, so don't leave it half done.

Once you're in, add `PHPIPAM_DISABLE_INSTALLER` with the value `true` to its settings and redeploy, which switches the installer off and stops the login page nagging about it. A fresh install comes with a couple of sample sections and subnets you can delete. The `cron` container scans every hour, pinging the subnets where you've ticked Check hosts status and adding anything new it finds on the ones with Discover new hosts.

Everything lives in the `phpipam-db` folder, apart from a custom logo in `phpipam-logo`.

Docs: https://phpipam.net/documents/
