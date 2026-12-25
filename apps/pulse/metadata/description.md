Monitoring for Proxmox, Docker, Kubernetes, TrueNAS and plain Linux servers on one page, with history graphs, backup checks, uptime checks and alerts by email, Telegram, Discord, ntfy and more.

Open `http://<your-host>:7655` and it'll ask for a one-time token. To get it, open the container's console, run `/app/pulse bootstrap-token` and paste what it prints. You then create the admin account on the next step, where you can also switch off the anonymous usage stats, which are on by default.

Pulse starts off empty, so add what you want to watch under Settings --> Infrastructure. Proxmox and TrueNAS connect with an API token, but Docker (this server's containers included) needs a small agent installed on the host itself. Its install command uses the address you opened Pulse on, so go in by your server's IP rather than localhost. Website and ping checks don't need any of that.

It won't send any alerts until you press Turn on delivery on the Alerts page, and for something on your own network, like ntfy or Gotify, you've also got to add its address under Settings --> System --> Network --> Webhook Security.

Everything's kept in the `pulse-data` folder, and it runs fine over plain http. It checks GitHub for new releases. There's a paid plan, but monitoring, history and alerts are all in this free one.

Docs: https://github.com/rcourtman/Pulse/tree/main/docs
