Expense splitter for trips, flatmates and nights out, tracking who paid for what in a shared group and working out who owes who, with no accounts needed, just a link to the group. Handles several currencies, categories and uneven splits.

Open `http://<your-host>:3800` and create a group. There are no accounts: anyone who can reach it can make a group, and anyone with a group's link can see and edit it, so share links with care and keep it off the open internet unless you mean to. Groups you've opened are listed in your browser, not on the server, so bookmark or save the link. Converting an expense from another currency asks api.frankfurter.dev for the rate, and the currency picker loads flags from flagcdn.com. Everything lives in Postgres, in the `postgres-data` volume.

Docs: https://github.com/spliit-app/spliit#readme
