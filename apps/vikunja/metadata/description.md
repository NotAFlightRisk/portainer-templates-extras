Task manager with lists, kanban boards, Gantt charts and tables. Has due dates, reminders, repeating tasks, labels, attachments and teams, works with CalDAV apps, and can import from TickTick, WeKan and Planka.

Open `http://<your-host>:3456` and create an account. There's no admin, so everyone who signs up gets the same kind of account, and only sees what's theirs or shared with them. Sign-ups stay open, so once you've all got one, add `VIKUNJA_SIGNUPS` to its settings, set to `false`.

Links for sharing a project with someone who hasn't got an account only work once you've filled in the address. The desktop app needs that too, along with `VIKUNJA_CORS_ENABLE` set to `true`.

Reminders show up under the bell at the top. To get them by email too, set `VIKUNJA_MAILER_ENABLED` to `true`, and add `VIKUNJA_MAILER_HOST`, `VIKUNJA_MAILER_USERNAME`, `VIKUNJA_MAILER_PASSWORD` and `VIKUNJA_MAILER_FROMEMAIL`. It uses port 587, unless you set `VIKUNJA_MAILER_PORT`. New accounts then have to confirm their email address before they can log in.

Everything's in the `vikunja-data` folder, attachments included. It works fine over plain http.

Docs: https://vikunja.io/docs
