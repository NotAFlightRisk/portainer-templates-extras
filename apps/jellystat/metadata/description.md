Statistics for Jellyfin and Emby: who watched what, when and on which device, with live sessions, watch history, per-user and per-library stats, custom reports and webhooks.

Open `http://<your-host>:3060` and do the setup straight away, as whoever gets there first makes the admin login. It then asks for your Jellyfin or Emby address and an API key (in Jellyfin that's Dashboard --> API Keys). The address has to be one this container can reach, like `http://192.168.1.20:8096`, not `localhost`. It only counts plays from when it's running, but Settings --> Background Tasks --> Playback Reporting Import brings in older ones if you use that plugin.

Coming from Jellystat V1? V2 needs its own database, so leave the old stack where it is and deploy this one under another name and port. Take a backup in V1 and stop it, then upload that file here under Settings --> Backups and hit restore.

Stats live in Postgres (the `jellystat-db` folder), and its daily backups go in `jellystat-backups`. It checks GitHub for updates.

Docs: https://github.com/JellyStat/Jellystat#readme
