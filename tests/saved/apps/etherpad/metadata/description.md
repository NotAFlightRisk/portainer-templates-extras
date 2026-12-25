Collaborative text editor where everyone types in the same document at once, with history, chat and plugins. This one runs on Postgres.

Open `http://<your-host>:9001` and start a pad. Anyone who can reach it can create and edit pads, so keep it off the open internet or put a login in front of it. The admin panel is at `/admin`, user `admin`. Pads are stored in Postgres, in the `postgres-data` folder.

Docs: https://docs.etherpad.org
