Inventory for electronic parts, where you keep track of what's in which drawer, with datasheets, footprints, suppliers and prices for each part, projects and their bills of materials, and labels with QR codes for your boxes.

The first start sets up the database, which takes a minute. Then open `http://<your-host>:8280` and log in as `admin` with the admin password, and it'll ask you to pick a new one straight away. The password field is only read on that first start, so changing it later does nothing.

There are no open sign-ups, and the admin adds everyone else from the sidebar under Tools --> System --> Users. Parts live in a SQLite database in the `part-db-db` folder, with uploaded files in `part-db-media` and `part-db-uploads`, and the database gets backed up into the uploads folder before each update changes it.

Docs: https://docs.part-db.de/
