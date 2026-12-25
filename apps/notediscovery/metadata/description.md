Markdown notes app that keeps everything as plain files in folders. Full-text search, wiki-style links with backlinks and a graph view, tags, templates, drawings, Mermaid and maths, themes, and read-only share links for single notes.

Open `http://<your-host>:8020` and log in with the password. There's one password and no user accounts, so anyone you give it to sees all the same notes.

Notes are plain markdown files in the `notediscovery-data` folder, with uploads in an `_attachments` folder beside each note and note templates in `_templates`. Settings --> Your notes --> Download gets the lot as a zip. The share button on a note makes a link that lets anyone who has it read that one note without logging in.

To change the password, edit it in its settings and redeploy. Put it behind HTTPS before it goes anywhere near the internet, since the password is sent as plain text otherwise.

Docs: https://github.com/gamosoft/NoteDiscovery/tree/main/documentation
