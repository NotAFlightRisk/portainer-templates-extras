Personal finance app for keeping your whole net worth in one place, with accounts, investments, budgets, transaction rules, CSV imports and reports, plus an optional AI assistant. A community fork of Maybe Finance.

Give it a minute on first start while it sets up the database, then open `http://<your-host>:3400` and pick "create your account". The first account becomes the super admin. Sign-ups stay open after that, and everyone else gets their own separate household, so close them under Settings --> Self-Hosting --> Onboarding, or add `SURE_ONBOARDING` = `closed` (or `invite_only`) to its settings and redeploy.

Exchange rates and share prices come from Twelve Data with a free key, or switch both to Yahoo Finance (no key) on the same page, and the AI assistant wants an OpenAI-compatible key there too. Bank syncing is optional.

A worker container runs imports, syncs and the scheduled jobs. Your data lives in Postgres, in the `postgres-data` folder, and uploads in `sure-storage`.

Docs: https://github.com/we-promise/sure/blob/main/docs/hosting/docker.md
