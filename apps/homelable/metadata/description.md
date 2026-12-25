Network diagram for your homelab: scan for devices, arrange them on a canvas with the links between them, and see live which are up. Imports from Proxmox, UniFi, Unraid, Tailscale and more.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Set the **address** to exactly what you'll type into your browser, `http://` and port included. With the wrong address it all still works, but devices going up or down don't show until you reload the page. Then open `http://<your-host>:3650` and log in as **admin** with your password. To change the password later, edit it in its settings and redeploy.

The canvas starts off with a made-up demo network, which you can delete. To map your own, click Scan Network, put in your range (like `192.168.1.0/24`), then add what it finds from Device Inventory. It scans from inside Docker, so it can see the devices on your network but not their MAC addresses, which means that a device whose IP changes shows up as a new one.

One-off imports from Proxmox, Unraid, Tailscale and so on ask for their login in the import window, but syncing them on a schedule needs settings that this template leaves out. Floor plan images have to be under 1 MB for now.

Everything lives in the `homelable-data` folder. No analytics, but the page checks GitHub for new versions, and any brand icons you pick load from jsDelivr.

Docs: https://github.com/Pouzor/homelable
