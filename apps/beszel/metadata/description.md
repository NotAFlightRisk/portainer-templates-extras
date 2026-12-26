Server monitoring that's light and quick to set up. A small agent on each server sends back its CPU, memory, disks, network, temperatures and Docker containers, and you get history, charts and alerts.

Open `http://<your-host>:8630` straight away, since whoever gets there first makes the admin account.

This is only the hub, so it won't show anything until there's an agent on each server you want to watch, this one included. Click Add System, and it gives you a compose file or a command to run on that server, with the key already in it.

Alerts can go to ntfy, Gotify, Discord and plenty more, under Settings --> Notifications. The links in them go to `http://localhost:8090` until you add `BESZEL_HUB_APP_URL` to its settings, set to the address you open it on.

The history and settings are in the `beszel-data` folder.

Docs: https://beszel.dev/guide/getting-started
