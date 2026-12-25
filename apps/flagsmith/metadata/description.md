Feature flags and remote config for your apps: switch features on per environment, roll out to a percentage or a segment of users, and change values without a deploy, with SDKs for most languages.

The first start takes a minute or two while it builds the database. Then open `http://<your-host>:8600` straight away and click _Get Started_, as whoever gets there first makes the admin account and the first organisation. The free self-hosted edition allows one project per organisation, so for another project click the logo at the top left, then _Create Organisation_.

There's no email set up, so email invites and password resets won't send. Bring teammates in with the invite link under _Users and Permissions_ instead. Anyone who can reach it can sign up too, so once your people are in, add `FLAGSMITH_PREVENT_SIGNUP` set to `true` to its settings and redeploy (that closes the invite link as well).

Point your apps' SDKs at `http://<your-host>:8600/api/v1/`. Everything lives in Postgres, in the `postgres-data` folder.

Two things phone home. On every start the server sends Flagsmith a count of your organisations, projects, flags and users (add `FLAGSMITH_TELEMETRY` set to `false` to stop it). And the dashboard loads its own feature flags from Flagsmith's cloud, sending your user id, email and organisation name along with them. To keep that in-house, make an organisation just for this with one project in it, copy the client-side key from that project's _SDK Keys_ page, then add `FLAGSMITH_UI_FLAGS_KEY` set to that key and `FLAGSMITH_UI_FLAGS_URL` set to `/api/v1/`, and redeploy.

Docs: https://docs.flagsmith.com/deployment-self-hosting
