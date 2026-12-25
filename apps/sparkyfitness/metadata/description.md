Fitness tracker for food, exercise, water, sleep, fasting, mood and body measurements, with goals, long-term reports and family sharing, plus sync from phone health apps, Fitbit, Strava and more.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:3004`: the port you're using, and no slash at the end. SparkyFitness only accepts logins from that address, so if it's wrong the page still loads but signing up or logging in fails with _Invalid origin_. To fix it, change the address in its settings and redeploy.

Don't change the encryption key or auth secret once it's running: a new key can't read the API keys you've saved, and a new secret logs everyone out and locks out anyone using two-factor.

The first start takes a minute or so. Then open it and sign up, with the admin email if you set one, since that account gets the admin panel. Anyone who can reach it can sign up too, so once everyone's in, add `SPARKYFITNESS_DISABLE_SIGNUP` = `true` to its settings and redeploy.

Food search works straight away through Open Food Facts and a few other free databases. The server fetches news from the project's GitHub, and checks there for new releases unless you turn off _Check for New Releases_ in the admin panel. Everything you log lives in Postgres, in the `sparkyfitness-db` folder, with photos in `sparkyfitness-uploads` and backups from the admin panel in `sparkyfitness-backup`.

Docs: https://codewithcj.github.io/SparkyFitness/
