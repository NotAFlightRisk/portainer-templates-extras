Note-taking app for quick thoughts, which you write in Markdown and look back through as a timeline. Has tags, search, attachments and an API, and you pick which notes stay private and which ones anyone can see.

Open `http://<your-host>:5230` and make your account, which will be the admin. Sign-ups stay open after that, so to stop anyone else joining, tick Disallow user registration under Settings --> System and save.

Notes are private unless you pick something else when you write them. Even the public ones need a login to read, until you tick Allow public access on that same page.

Everything's in the `memos-data` folder, attachments included, and it works fine over plain http. If you set up email under Settings --> Notifications, add `MEMOS_ADDRESS` to its settings too, or the emails won't have links in them. The Map page gets its map from OpenFreeMap, and place names from OpenStreetMap.

Docs: https://usememos.com/docs
