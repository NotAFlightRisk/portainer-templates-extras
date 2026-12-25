Identity and single sign-on server, so your other apps can share one login over OAuth 2, OIDC, SAML or CAS, with a web UI for users, organisations, apps, MFA and social logins.

Open `http://<your-host>:8800` and log in as `admin` with the admin password. It's only read on the very first start, so change it later from the admin's own account page, not here.

Everyone in the built-in organisation is an admin, so put your users in an organisation of their own, and give each app that should log in through Casdoor an application with its redirect URL. Apps find it at `/.well-known/openid-configuration`, and Casdoor names itself after whatever address they reach it on, so keep that the same everywhere.

An update signs everyone out of Casdoor itself, as its sessions live in the container. Logos and pictures on its pages load from cdn.casbin.org. Users, apps and settings live in Postgres, in the `postgres-data` folder.

Docs: https://casdoor.org/docs/overview
