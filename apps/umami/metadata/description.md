Website analytics that doesn't use cookies or collect anything personal. Shows visitors, pages, referrers, countries and devices live, and has custom events, funnels, retention, session replays, teams and pages you can share.

Open `http://<your-host>:3350` and log in as `admin` with the password `umami`. It asks for a new password straight away, so do that before anyone else finds it. There's no sign-up page, so you add other people under Admin, in the menu under your name.

Next, add your site, and paste the tracking code from its settings into every page. If your site's on https then Umami has to be too, or browsers won't let it send anything. So a plain http address is fine for having a look around, but put it behind a proxy with HTTPS for the real thing.

Ad blockers block its script by name. To call it something else, add `UMAMI_SCRIPT_NAME` to its settings, like `stats.js`, then copy the tracking code again.

The two-factor key is only for two-factor logins, but once anyone's turned that on, it has to stay the same or they can't log in.

Umami tells its developers which version you're on, checks for new ones, and gets website icons from DuckDuckGo. Add `UMAMI_PRIVATE_MODE`, set to `1`, to stop all of that. Everything it collects is in the `umami-db` folder.

Docs: https://docs.umami.is
