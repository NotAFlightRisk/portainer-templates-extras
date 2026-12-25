Media tracker for films, TV, anime, manga, games, books, comics and board games, with ratings, progress, a calendar of upcoming releases and imports from Trakt, Simkl, AniList, IMDb and more.

Open `http://<your-host>:8700` and sign up - there's no admin, every account is its own tracker, and sign-ups stay open to anyone who can reach it. To close them, add `YAMTRACK_REGISTRATION` = `false` to its settings and redeploy.

Search works straight away using Yamtrack's own shared API keys, but the games, books and comics ones are rate limited, so add your own if you use those a lot (see the docs). Posters load from TMDB and the other sources in your browser. Settings --> Import takes your history from Trakt, Simkl, AniList, IMDb, Goodreads, Steam and more, and Settings --> Integrations hooks it up to Jellyfin, Plex or Emby.

Everything you track lives in the `yamtrack-db` folder (SQLite).

Docs: https://fuzzygrim.github.io/Yamtrack/
