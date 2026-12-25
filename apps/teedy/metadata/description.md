Document management for scans and everyday files: tag them, search inside them (text in images and PDFs gets read too), keep old versions and share a document by link.

Open `http://<your-host>:8077` and log in as **admin** with the password **admin**. Change it straight away under Settings --> User account, as until you do, anyone who can reach the page can log in as admin. There are no sign-ups, so add people under Settings --> Users.

Files dropped on Quick upload wait there until you tick them and click Add to new document, or you can start from Add a document. Text in images and PDFs is read in the background, so it turns up in search a few seconds later. A document's Share button makes a link that works without logging in.

Files are stored encrypted in the `teedy-data` folder and everything else in `teedy-db`, so back up both. The Give us a feedback tab sends whatever you type to api.teedy.io, and nothing else leaves your server. The image is amd64 only, so it won't run on a Raspberry Pi.

Docs: https://github.com/sismics/docs#readme
