IP toolbox for checking your own connection: your IPv4 and IPv6 addresses and where they look like they are, which sites you can reach, WebRTC and DNS leak tests, a speed test, and lookups for MTR, DNS records and whois.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The host is just that part of the address, like `192.168.1.20` or `myip.example.com`, with no `http://` and no port. MyIP's server only answers lookups for pages opened on a host it knows (plus localhost), so if it's missing or wrong the page loads but your IP cards sit there loading forever.

To fix it, change it in its settings and redeploy. More than one host goes in as a list with commas and no spaces, like `192.168.1.20,myip.example.com`, since a space quietly breaks the host after it.

Then open `http://<your-host>:18966`. There's no login and nothing stored. Checking your connection is the whole point, so the page talks to lots of outside services: its makers' ipcheck.ing probes, IP lookup services (through the server), leak-test servers and the sites in the connectivity test.

Docs: https://github.com/jason5ng32/MyIP#readme
