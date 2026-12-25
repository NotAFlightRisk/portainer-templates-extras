Localisation platform for translating your app's strings, with in-context editing, machine translation, screenshots, comments, import and export in most formats, and a CLI and SDKs to sync with your code.

Give it a minute or so on first start, then open `http://<your-host>:8085` and log in as `admin` with your password - the login box asks for an email, but `admin` works. There's a demo project to poke at.

Sign-ups are closed, so invite people from a project's Members page, which hands you a link to send them. To open sign-ups, add `TOLGEE_SIGNUPS` = `true` to its settings and redeploy. Once a day it sends Tolgee a count of your projects, languages, translations and users; add `TOLGEE_TELEMETRY` = `false` the same way to stop that.

Translations live in Postgres (the `postgres-data` folder), screenshots and avatars in `tolgee-data`. Some features, like tasks, glossaries, webhooks and SSO, need a paid licence, and machine translation wants your own key: add `TOLGEE_DEEPL_KEY` the same way for DeepL.

Docs: https://docs.tolgee.io/platform/self_hosting/running_with_docker
