Website and blogging platform with a rich editor, themes, plugins, comments and pages, run from a web console. This one runs on Postgres.

Open `http://<your-host>:8091` from the address you'll actually use, since the setup page saves it as the site's External URL. That page also creates the admin, and whoever reaches it first gets to, so do it straight away. The console is at `/console`. The sample post, About page, menu and category it starts with are in Chinese whatever language you pick, so rename or delete them there. Posts and settings live in Postgres, in the `postgres-data` volume, and uploads, themes and plugins in `halo-data`. The docs are in Chinese.

Docs: https://docs.halo.run
