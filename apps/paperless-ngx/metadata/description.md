Document manager that reads your scans and PDFs, so that you can search for anything in them. Sorts them by sender, type and tags, learns how you file things, and can pick up new ones from a folder or your email.

Give it a few minutes to start, then open `http://<your-host>:8010` and make your account, which will be the admin. Sign-ups close after that, and you add other people under Users & Groups.

Upload documents in the browser, or put them in the `paperless-consume` folder and they'll get picked up from there. The originals are kept in the `paperless-media` folder, and what it knows about them is in `paperless-db`, so back up both.

It can read English, German, French, Italian and Spanish already. For any others, add `PAPERLESS_EXTRA_LANGUAGES` to its settings, with their codes, like `pol`, and then put the same code in `PAPERLESS_LANGUAGE` too. It downloads them each time it starts.

It works fine over plain http, or behind a proxy with HTTPS. It can't read Word or Excel files, as that needs two more services. It takes about 1 GB of memory.

Docs: https://docs.paperless-ngx.com
