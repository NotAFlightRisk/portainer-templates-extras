Time tracker for freelancers and teams. Log hours against customers, projects and activities, then get reports, timesheets, exports and invoices out of it. Has rates, budgets, teams and an API.

The first start takes a minute or two. Then open `http://<your-host>:8650` and log in as `admin`, with the password you set. That and the email are only used the first time, so change them in Kimai after that.

Nobody can sign up by themselves, so add people under System --> Users. If it's behind a reverse proxy, add `KIMAI_TRUSTED_PROXIES` set to `REMOTE_ADDR` to its settings.

To let people reset their own passwords, add `KIMAI_MAIL_URL` (like `smtp://user:password@mail.example.com:587`), `KIMAI_MAIL_FROM` and `KIMAI_TRUSTED_HOSTS` there too. That last one is the host name you open it on, then `|127.0.0.1`, like `kimai.example.com|127.0.0.1`. Kimai turns away any other host, and the `127.0.0.1` is for its own health check.

Your hours are in the `kimai-db` folder, invoices in `kimai-data`, and any plugins you add go in `kimai-plugins`.

Docs: https://www.kimai.org/documentation/
