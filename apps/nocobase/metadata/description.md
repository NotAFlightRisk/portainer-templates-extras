No-code platform for building internal tools and business apps: define your own data tables and relations, then build pages, forms, kanbans and calendars on top, with roles, permissions and workflows.

The first start installs everything and takes a minute or two (the log shows a few APP_COMMANDING errors while it does, which is normal). Then open `http://<your-host>:13000` and sign in as `admin@nocobase.com` with your admin password. Changing `NOCOBASE_ADMIN_PASSWORD` later does nothing, so use Change password in the user menu at the top right instead.

Anyone who can reach it can sign up, and new accounts see nothing until you give their role some permissions. To stop sign-ups, untick Allow to sign up under Settings --> Authentication --> basic --> Configure.

Uploads and its generated keys live in the `nocobase-storage` folder, everything else in `postgres-data`.

Docs: https://docs.nocobase.com
