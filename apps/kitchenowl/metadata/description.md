Grocery list and recipe manager for households, with shopping lists that sync live between everyone, recipes you can add to the list in one go, a meal planner and shared expenses.

Open `http://<your-host>:8070` and the first page creates the admin account. There's no setup code, so do it straight after deploying. Sign-ups are off, so the admin adds everyone else under Settings --> Users, then adds them to a household's members. The SQLite database and uploaded photos live in the `kitchenowl-data` volume.

Docs: https://docs.kitchenowl.org/latest/self-hosting/
