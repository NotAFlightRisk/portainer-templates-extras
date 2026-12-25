Habit tracker without goals or targets, where you just tick off each day and see the streaks, a heatmap per habit, notes on any day, and an API for ticking things off from elsewhere.

Open `http://<your-host>:8190` and register with an email and password. Sign-ups stay open to anyone who can reach it, and each account gets its own habits. Once everyone who needs one has an account, add `BEAVER_MAX_USERS` to its settings with the number of accounts there are now, and update the stack, which closes registration. Habits live in a SQLite database in the `beaver-habit-tracker-data` volume, and the menu --> Tools --> Export saves them as JSON. Put it behind HTTPS before it goes anywhere near the internet.

Docs: https://github.com/daya0576/beaverhabits/wiki
