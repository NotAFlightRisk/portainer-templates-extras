Spreadsheet-like interface for PostgreSQL, for browsing, editing and linking tables without SQL, building queries by pointing and clicking and importing CSVs. Runs on its own database or connects to Postgres you already have.

Open `http://<your-host>:8250` and make the admin account straight away, as whoever gets there first owns it. That page comes with two boxes ticked, a one-time install ping and anonymous usage stats, both sent to Mathesar, so untick them if you'd rather not (usage stats can also be switched off under Administration --> Settings).

Connect Database --> Create a New Database makes one on the bundled Postgres, with sample data if you like, or point it at a Postgres server you already run.

Your browser checks GitHub for new releases. The bundled database lives in the `postgres-data` folder, and the secret key that encrypts saved database passwords is made on first start in `mathesar-secrets`, so keep both.

Docs: https://docs.mathesar.org
