Trip planner for working out each day of a holiday on a map, with bookings, budgets, packing lists and live editing with whoever's coming along.

Open `http://<your-host>:8099` and sign in as `admin@trek.local`. The password's printed in the container's logs on first start, over a thousand lines up, so have it show the last 5000 and search for `Password:`. TREK makes you pick a new one straight away.

Anyone who can reach it can register their own account, so switch off Password Registration under Admin --> Security if that's not what you want. Place search, address search and routing go through TREK's own servers at liketrek.com, under a key the install fetches for itself. To send nothing there, add `TREK_SERVICES` = `off` and `TREK_PLACES_ENABLED` = `false` to its settings and update the stack.

The database and its encryption key live in the `trek-data` folder, and every upload in `trek-uploads`.

Docs: https://github.com/liketrek/TREK/wiki
