Feed generator that makes RSS and Atom feeds for hundreds of sites that don't have one, like YouTube channels, GitHub issues and news sites, so you can follow them in any feed reader.

Open `http://<your-host>:3150`, find a site in the list, fill in what it asks for and hit Generate feed. That opens a preview with a button for each format, and the Atom one (or whichever your reader takes) is the link to give your reader.

There's no login unless you set the access token, and nothing to back up, since feeds are only cached for a while inside the container. Bridges break whenever sites change, so this follows the image they rebuild from their main branch on every fix, rather than their rare releases.

It won't fetch anything on your LAN, but anyone who can reach it can make it fetch public sites, so keep it on your own network or set the token.

Docs: https://rss-bridge.github.io/rss-bridge/
