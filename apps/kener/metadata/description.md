Status page with built-in monitoring: it checks your sites, APIs, ports and DNS on a schedule and shows uptime, response times, incidents and planned maintenance on a public page.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:3700`: the port you're using, and no slash at the end. Kener refuses any form sent from another address, so if it's wrong the status page still shows but signing in or saving anything gives you _Cross-site POST form submissions are forbidden_. To fix it, change the address in its settings and redeploy.

Then go to `/account/signin` straight away, as the first person there sets up the admin account. New monitors need a type under Configuration (the service URL on its own is just a link), and only show on the public status page once you add them to it under Pages. The two sample monitors check kener.ing and load their icons from there for every visitor, so delete them when you've added your own.

Settings, monitors and their history live in the `kener-data` folder.

Docs: https://kener.ing/docs/
