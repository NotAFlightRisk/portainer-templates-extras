Energy manager for the home that charges your electric car from spare solar or when power's cheapest, and looks after home batteries, heat pumps and smart plugs too. Works with hundreds of chargers, inverters, meters and cars.

Open `http://<your-host>:7070` and whoever gets there first sets the admin password. The setup then walks you through your time zone, solar, battery, meter and charger, and restarts itself at the end. If you just want a look around first, pick the demo devices. Without the password, anyone who can reach it can still see your energy use and change the charging mode, so keep it on your own network.

Chargers that connect over OCPP need to be pointed at `ws://<your-host>:8887/` (or whichever OCPP port you picked). Devices in your network aren't suggested from inside a container, so type in their addresses. SMA Home Manager, KEBA and EEBus devices can't reach it this way either, so for those skip this and use the host network example in [evcc's Docker docs](https://docs.evcc.io/en/installation/docker).

Most of the chargers, including OCPP ones, need a paid sponsor token (there's a free trial), and the setup tells you which when you pick one. Your settings and charging history are all in the `evcc-.evcc` folder.

Docs: https://docs.evcc.io/en/
