File list that puts your cloud drives and storage behind one web UI and WebDAV server, from OneDrive, Google Drive, Dropbox and S3 to SMB, FTP and local folders, with previews, share links and offline downloads.

Open `http://<your-host>:5244` and the setup page asks for an admin username and password. Whoever gets there first owns it, so do it straight away.

Nothing's listed until you add a storage, from _Manage_ at the bottom of the page, then Storages --> Add: pick a cloud drive, or _Local_ with root folder `/opt/openlist/files` for files kept in the `openlist-files` folder. Settings, users and the database live in `openlist-data`.

WebDAV is at `/dav` with the same login, but read-only until you tick _WebDAV manage_ on your user under Manage --> Users. Logins are only kept in memory, so a restart or update signs everyone out. The logo, favicon and PDF and ePub viewers load from res.oplist.org, and Office files go through Microsoft's or Google's viewer, which only works for files they can reach (change it under Settings --> Preview).

Docs: https://doc.oplist.org
