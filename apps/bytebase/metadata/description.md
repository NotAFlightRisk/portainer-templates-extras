Database change management for teams. Plan, review and roll out schema changes to Postgres, MySQL and 20-odd other databases with a full history, or query them from a web SQL editor.

Open `http://<your-host>:8093`. That page creates the admin, and whoever reaches it first gets to, so do it straight away. Sign-ups stay open after that (new people join as members), so tick Disallow self-service signup under Settings --> General if anyone else can reach it, and set the External URL there to the address you actually use.

Each time it starts, Bytebase sends the first account's email address, everyone's email domains and your SQL review rules to bytebase.com, unless you untick Participate in improvement program on that same page.

When you add a database, use your host's IP rather than `localhost`, which is the Bytebase container itself. The free Community plan covers 20 users and 10 instances. Bytebase keeps everything in Postgres, in the `postgres-data` folder, and any sample instance you start in `bytebase-data`.

Docs: https://docs.bytebase.com/get-started/self-host/deploy-with-docker
