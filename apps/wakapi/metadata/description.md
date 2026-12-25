Coding time tracker that works with the WakaTime editor plugins. Point them at your own server and get stats per project, language, editor and machine, plus badges you can put in a README.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:3100` and sign up. The first account is the admin. Sign-ups stay open, so once you've made yours add `WAKAPI_ALLOW_SIGNUP` = `false` to its settings and update the stack. The setup page shows the `~/.wakatime.cfg` lines for your editor's WakaTime plugin, with your API key. Invite links point at localhost until you add `WAKAPI_PUBLIC_URL` (like `http://192.168.1.10:3100`) there too. The logged-out front page loads one badge image from badges.fw-web.space. Everything lives in SQLite, in the `wakapi-data` volume.

Docs: https://github.com/muety/wakapi#readme
