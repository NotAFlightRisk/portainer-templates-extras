File server in one Python app, with resumable uploads, thumbnails, search and a music player in the browser, plus WebDAV for mounting it as a drive.

Open `http://<your-host>:3923` and you'll land on a login box that only wants the password, no username. Logged in, you can upload, make folders, move, delete and see everything, while anyone else just gets that login box (upstream's own default is read-write for everyone). Files live in the `copyparty-files` volume, and the search index, thumbnails and logins live in `copyparty-config`. WebDAV clients connect to the same address, with any username and that password. Its _switch to https_ button uses a certificate built into every copyparty, so it's no real protection, and a reverse proxy is the way to get proper HTTPS.

Docs: https://github.com/9001/copyparty#readme
