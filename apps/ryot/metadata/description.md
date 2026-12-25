Tracker for the films, shows, books, anime, music and podcasts you get through, plus your workouts: progress, ratings, reviews and stats in one place, with imports from Trakt, Goodreads, Jellyfin, Plex and more.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:8880` and sign up: the first account becomes the admin. Anyone who can reach it can sign up after that, so once you're in, add `RYOT_SIGNUPS` = `false` to its settings and redeploy.

Anime, manga, podcasts and workouts work straight away, and books and music do once you switch the search source to Open Library or MusicBrainz (the default ones want API keys). Films and shows need the TMDB token.

Ryot sends page views and a few events to its developer's Umami analytics from your browser. To stop it, add `RYOT_TELEMETRY_OFF` = `true` to its settings and redeploy. Everything lives in Postgres, in the `postgres-data` folder.

Docs: https://docs.ryot.io
