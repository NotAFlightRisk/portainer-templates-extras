# Contributing

Thanks for taking the time 🎉<br />
New apps, fixes to existing templates and tweaks to the scripts are all welcome. By joining in, you agree to our [Code of Conduct](./CODE_OF_CONDUCT.md).

---

## Ways to contribute

- 📦 **Add an app** - see below, it's two small files
- 🙋 **Request an app** - open a [request](https://github.com/NotAFlightRisk/selfhosted-templates/issues/new?template=request_app.yml) and someone else can write it
- 🐛 **Report a broken template** - open a [bug report](https://github.com/NotAFlightRisk/selfhosted-templates/issues/new?template=broken_template.yml)
- 🔒 **Report a vulnerability** - please *don't* open a public issue, see [SECURITY.md](./SECURITY.md)

---

## Adding an app

### 1. Check it's not already out there

It shouldn't be in this list or the [main portainer-templates list](https://portainer-templates.as93.net). That one pulls this list in too, and drops any app it already has, so a duplicate here just vanishes.

---

### 2. Write the compose file

Make `apps/<name>/compose.yml`, where `<name>` is lowercase letters, numbers and dashes. The quickest way is to copy the closest existing app and change everything. `apps/wallos` is about as simple as they get, and `apps/etherpad` has a database.

The bits that trip people up:

- `image` is the official image with a tag. A major version tag like `:3` is best if they publish one, `:latest` if that's all there is.
- `restart: unless-stopped` on every service, and no `container_name` or `build`.
- The host port is a variable, like `"${<APP>_PORT:-8080}:80"`.
- Every path holding data that has to survive an update gets a volume. Caches and temp folders can be skipped.
- Named volumes only. A relative bind like `./config` resolves somewhere inside Portainer's own data folder, not this repo, and an absolute one reaches into the host.
- Optional variables look like `${VAR:-default}`, required ones like `${VAR:?say what's missing}`. A variable that isn't in the compose file never reaches the app, so if your note tells people to add one, map it here too.
- Give the database a healthcheck, make the app wait on it with `depends_on`, and pin the database to a major version (`postgres:17-alpine`).
- Some platforms don't send anyone to an app until it's healthy. So if its image only checks itself every few minutes, speed that up with `healthcheck: { interval: 10s }`.
- CapRover runs your `command` or `entrypoint` in an empty container before it has the right image, so make sure that it can't write to a volume there.
- If one service needs another, put its hostname in `environment` (like `DB_HOST: postgres`), even if the image knows it already. Some platforms rename every service, so the scripts have to know where to change it.
- Pick names and a default port you're happy with. Once people have deployed it, renaming a service, volume or variable breaks their next update, or starts it off with no data, and a new port moves it somewhere else.

---

### 3. Write the details

`apps/<name>/app.yml` goes next to it, with everything about the app that the compose file doesn't say. Ports, defaults and which settings are required are all read from the compose file, so don't repeat them here.

- `name` is the app's own name, spelt the way the project spells it.
- `tagline` says what it does in under 80 characters, since that's all some platforms have room for.
- `description` is one or two plain sentences on what it is (Portainer doesn't render Markdown here).
- One to three `categories`, from the list in [`scripts/schemas/app.json`](../scripts/schemas/app.json). Portainer's filter matches exact names, so new ones fragment the list.
- `source` links to its repo, and `docs` to wherever setting it up is explained. `logo` is the project's own square logo, as an `https` link on its default branch.
- `web` is the `service` and `port` people open in their browser. That's the port inside the container, so the 80 in `8080:80`. Add a `path` if the front page isn't the place to start.
- `settings` has an entry for each variable in the compose file, in the order they'll show on the form. They all need a `label`, plus a line of `help` if that doesn't say enough.
- `options` turns a setting into a dropdown, like `{ "false": "No", "true": "Yes" }`. The default in the compose file has to be one of them.
- Portainer sends every setting on the form, even the blank ones. If something breaks when it's empty, or hardly anyone will need it, give it `advanced: true` to keep it off the form, and say in the note when to set it.
- Anything secret needs to say what makes a good one, so that platforms which can fill it in for you do. Never give it a default.
  - `secret: hex 32` is for ones nobody ever types in, like a database password. That's what `openssl rand -hex 32` gives you, and `base64 32` works too.
  - `password: hex 16` is for ones people need to see, like what they log in with, or a token that goes in a URL. If it has to come from somewhere else, like an API key, use `password: chosen`.
- Secrets aside, the only thing worth making someone fill in is the address they'll open the app on, and only for apps that build every link from it or refuse any other address. Name it `<APP>_URL`, make it required in the compose file, mark it `url: full` (or `url: host` if it's just the host name), and say in the `note` exactly what to type and what breaks if it's wrong.
- `proxied` is the value a setting needs behind a reverse proxy, like Etherpad's `ETHERPAD_TRUST_PROXY`.
- `owner` is for images that don't run as root. Some platforms keep each volume in a folder, and an app can't save anything in one that belongs to somebody else. Leave it out unless `smoke.py --as umbrel` tells you what to put, like `wallos-db: "82:82"`. If an app only works with a real volume, use `skip: { folders: why it needs one }` instead.
- `arm64: false` is for apps with an image that's only built for x86, so they don't get offered to anyone on a Raspberry Pi. `online.py` will tell you if it needs one.
- `login` is for apps that come with an account. Give the `username` and `password`, or the names of the settings that they're in, and a `path` if you don't log in on the front page.
- `note` is what people read before they deploy it. Say how the first login works and where the data lives, and write `{url}` for the address it's on. What to fill in, how to make the secrets and the link to the docs all get added for you. It's Markdown, but only bold, italics, `code` and links. If it gets long, then leave a blank line to start a new paragraph.

---

### 4. Check it, then open a PR

```bash
python scripts/build.py --check  # says what's wrong, and where
python scripts/smoke.py <name>   # starts it in Docker with the defaults and checks it answers
python scripts/online.py         # logo, image tag, and no clash with the main list
```

Then open a PR titled `feat: add <app>` with just your two files in it. CI runs the same checks and starts your app for real, along with the versions that Dokploy, Coolify, CapRover, TrueNAS, Runtipi, Umbrel and CasaOS get. Add `--as` and one of those (like `--as dokploy`) to the `smoke.py` command if you need to try it yourself. Once it's merged, `templates.json`, the README and the website all get updated.

If you can, also deploy it from Portainer itself. The template always points at this repo's compose file, so to try your own, add it as a Git stack from your fork instead (Stacks --> Add stack --> Repository). Then log in, and check your data survives a redeploy. It's the only test that catches everything.

To see what the form and note look like, run `python scripts/build.py --out dist`, then `python -m http.server -d dist 8765`, and give Portainer `http://<your-ip>:8765/templates.json` as its App Templates URL.

---

## Pull requests

1. **Open an issue first** for anything bigger than an app. Saves you writing code we might not merge.
2. **Fork it**, and branch off `main`.
3. **Keep it focused.** One app, or one fix, per PR.
4. **Run the checks above.** If you've touched the scripts, run `python scripts/validate.py`, `python -m unittest discover -s tests` and `ruff check` too. If you meant to change what a platform gets, `python tests/test_samples.py` saves new copies for the tests to compare with. CI then tries that platform for real - it installs it, adds a few apps, updates them and checks their data's still there (all but TrueNAS and ZimaOS, as they each need a whole machine to themselves). `python scripts/try_on.py <platform>` does the same for you, but use a spare machine, as a few of them take over the whole thing.
5. **Open the PR**, fill in the template, and link the issue it closes.

Don't worry about getting it perfect first time, we're happy to help get it over the line.

---

### Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org/), and the release notes are generated from them:

```
feat: add wallos
fix: give convertx a volume for its uploads
docs: clarify the stack rules
```

Types are `feat`, `fix`, `docs`, `refactor`, `test`, `perf`, `build`, `ci` and `chore`. Breaking changes get a `!` (like `feat!:`) plus a `BREAKING CHANGE:` footer.

---

## Licensing

By contributing, you agree that your work is licensed under the [MIT License](../LICENSE) that covers this project.
