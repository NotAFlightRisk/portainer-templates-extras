URL shortener you run yourself: short links on your own address with custom keywords, click stats with referrers and countries, bookmarklets and an API for making links from scripts.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:8400`: the port you're using, all lowercase, and no slash at the end. YOURLS builds every short link, page and button from it, so if it's wrong `/admin` sends you off to that address to install, any page you do reach has no styling and won't shorten anything, and short links point at the wrong place. To fix it, change the address in its settings and redeploy.

Then open `/admin` on that address (the bare address just says Forbidden, that's normal), click _Install YOURLS_ once to set up the database, and log in with the admin username and password you set. The login lives in its settings, so that's where you change the password.

The install adds three sample links to yourls.org, delete them if you like. Short links are public, and so are their stats pages (add a `+` to any short link), which load their charts and site icons from Google. For scripts, use the signature token under Tools rather than your password, and set a cookie key so the token survives updates. Links and stats live in the `db-data` folder.

Docs: https://yourls.org/docs
