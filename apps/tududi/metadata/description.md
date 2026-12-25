Task manager for organising your life into areas, projects and tasks, with notes, tags, recurring tasks, Today and Upcoming views, and CalDAV sync with your other apps.

Open `http://<your-host>:3002` and log in with the admin email and password. The welcome page you land on first plays an intro video from YouTube. Sign-ups are off, so add other people from Access in the sidebar. The account is only made on the first start: changing the password here later does nothing (change it in your profile instead), and changing the email makes a second admin.

Tasks, notes and settings live in PostgreSQL in `postgres-data`, attachments in `tududi-uploads` and backups in `tududi-backups`.

Coming from an older version of this template? tududi 2 dropped SQLite, so it won't start while your old data's still in `tududi-db`, and nothing in there gets touched. To move it across, add `TUDUDI_VERSION` = `1.15.1` to its settings and redeploy, then on Backup & Restore make a backup and download it. Next swap `TUDUDI_VERSION` for `TUDUDI_SQLITE_MOVED` = `true`, redeploy, and import that file on the same page. Keep the same admin email and session secret throughout. Their [moving guide](https://github.com/chrisvel/tududi/blob/main/docs/30-moving-to-postgres.md) has the details.

Docs: https://docs.tududi.com
