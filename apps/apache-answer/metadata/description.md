Question-and-answer site for a community, product forum or team knowledge base, with voting, accepted answers, tags, reputation and badges.

Open `http://<your-host>:9080` from the address you'll actually use, since the setup wizard saves it as the Site URL that links and uploads are built from. On the database step pick **SQLite** (it defaults to MySQL, which isn't there) and leave the file as `/data/answer.db`. The last step creates the admin, and whoever reaches the wizard first gets to, so do it straight away.

Sign-ups stay open but need email verification, so new accounts can't post until you set up Admin --> Advanced --> SMTP, or close them under Advanced --> Login. The database, config and uploads all live in the `apache-answer-data` folder.

Docs: https://answer.apache.org/docs
