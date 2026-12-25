Project management for small teams: kanban boards, a backlog, Gantt charts, labels, time tracking and GitHub, GitLab or Gitea issue sync, in workspaces you invite people into.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:5173`: the port you're using, and no slash at the end. Your browser reaches Kaneo through that address, so if it's wrong every page just says _Something went wrong!_. To fix it, change the address in its settings and redeploy.

Then open it straight away, as the first account made becomes the instance admin. After that anyone who can reach it can sign up, or carry on as a guest, and get a workspace of their own (they can't see yours), so once your people are in, add `KANEO_DISABLE_REGISTRATION` set to `true` to its settings and redeploy. Invite people from the sidebar: with no email set up you get a link to send them, and it still works with sign-ups closed.

Personal ntfy, Gotify and webhook notifications need a `KANEO_NOTIFICATION_KEY` in its settings, so add one if it isn't there yet (`openssl rand -hex 32`). File uploads in tasks and comments need S3-compatible storage, which this stack doesn't include. Everything else lives in Postgres, in the `postgres-data` folder.

Docs: https://kaneo.app/docs
