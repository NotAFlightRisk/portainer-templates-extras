Python notebooks saved as plain .py files, where running a cell reruns everything that depends on it, with SQL cells, interactive widgets and a dataframe explorer built in. pandas, Polars, DuckDB and Altair come installed.

Open `http://<your-host>:2718` and log in with the password. The home page lists every notebook in the `marimo-notebooks` volume, marimo's tutorials included, and new ones save there as plain `.py` files. Your settings live in `marimo-home`. Packages you add from inside a notebook go into the container rather than a volume, so they're gone after an update and you'll need to install them again. Whoever logs in can run any Python on the server, so keep it off the open internet unless it's behind HTTPS.

Docs: https://docs.marimo.io
