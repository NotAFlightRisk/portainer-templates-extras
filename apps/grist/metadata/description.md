Spreadsheet that works like a database, with typed columns, Python formulas, linked tables, charts and forms.

Open `http://<your-host>:8484`. It asks for a **boot key** first, which Grist prints in the container's logs every time it starts (look for `BOOT KEY`), then an admin email, then walks you through Quick setup.

Take care on its sign-in step: _No authentication_ means anyone who can reach the port can open and edit everything, so only pick it on a private network. _Sign in with getgrist.com_ and forwarded headers (for Authelia and the like) are the free options, and OIDC needs an activation key. The last step has product telemetry switched on, so untick it there if you'd rather it didn't.

Documents, users and settings all live in the `grist-data` folder.

Docs: https://support.getgrist.com/self-managed/
