Automation you build by joining up blocks in your browser. Take a message from a sensor, a website or a schedule, change it however you like, and send it on. There are thousands of add-ons, and it's a favourite for smart homes and MQTT.

Open `http://<your-host>:1880` and log in with your username (it's `admin` if you left that blank) and password. To change either of them later, change it here and redeploy.

The login only covers the editor. Any web pages or webhooks that you make with an `http in` block, and any dashboards, are open to everyone who can reach the port. So keep it on your own network, or put a reverse proxy with a login in front.

Your flows, saved passwords and any add-ons you install are in the `node-red-data` folder, along with the key that unlocks those passwords, so back all of it up. The rest of the settings are in `settings.js` in there too. It can't see USB sticks like Zigbee ones, so use something like Zigbee2MQTT for those and connect it over MQTT.

The first time you log in, it asks if you'd like update notifications. Those send the developers some anonymous stats, and nothing's sent unless you say yes. It works fine over plain http.

Docs: https://nodered.org/docs/getting-started/docker
