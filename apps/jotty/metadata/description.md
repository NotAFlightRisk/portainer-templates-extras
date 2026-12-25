Checklists and notes app that keeps everything as plain Markdown files, with kanban boards, sharing between users, optional note encryption and a mobile-friendly PWA.

Open `http://<your-host>:1122` and you'll land on a setup page, where whoever gets there first creates the admin account. There are no open sign-ups after that, the admin adds everyone else from the user menu under Settings --> Admin Dashboard --> Users.

Checklists and notes are plain Markdown files in the `jotty-data` folder, with users and sessions alongside them, and themes and custom CSS are in `jotty-config`, so everything survives updates.

It runs fine over plain http. If you put it behind an HTTPS proxy, add `JOTTY_HTTPS` = `true` to its settings and update the stack, so the login cookie is marked secure. No analytics, but the server checks GitHub for new releases, which you can switch off with Notify me of new updates under Admin Dashboard --> App preferences.

Docs: https://github.com/fccview/jotty/tree/main/howto
