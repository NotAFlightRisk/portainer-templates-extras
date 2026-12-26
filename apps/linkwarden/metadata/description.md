Bookmark manager that keeps a screenshot, a PDF and a readable copy of every page you save. Sort links into collections, share them with other people, search all the text inside, and highlight as you read.

The first start takes a minute or two. Then open `http://<your-host>:8660` straight away and sign up, as the first account is the admin. Anyone else who can reach it can sign up too, so once everyone's in, add `LINKWARDEN_CLOSE_SIGNUPS` set to `true` to its settings and redeploy.

It opens each page in a browser of its own to save it, so give it a couple of GB of memory. The copies are in the `linkwarden-data` folder, and your links are in `linkwarden-db`.

Site icons come from Google, and your browser checks linkwarden.app for news about new versions.

Docs: https://docs.linkwarden.app/self-hosting/installation
