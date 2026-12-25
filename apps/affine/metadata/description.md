Workspace that mixes docs, whiteboards and databases, so a page can flip between writing and an endless canvas. Edits sync to this server as you type.

Open `http://<your-host>:3010`. The first start takes a minute while it sets up the database, then it asks you to create the admin account, and whoever gets there first does, so do it straight away. The workspace it opens is only saved in your browser, so make a new one from the workspace menu (it goes on this server by default) and keep your docs there.

In the admin panel at `/admin`, set the External URL under Settings --> Server to the address people actually use, or invite links point at localhost. New accounts can't invite anyone or make share links for their first 24 hours, which you can change under Settings --> Auth. Sign-ups need email (Settings --> Notification), so until then add people yourself under Accounts.

Docs live in Postgres, in the `postgres-data` folder, uploads in `affine-storage`, and the server's own key in `affine-config`.

Docs: https://docs.affine.pro/self-host-affine/
