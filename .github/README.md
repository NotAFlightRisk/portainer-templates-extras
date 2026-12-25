<h1 align="center">Selfhosted Templates: website</h1>
<p align="center">
<i>The site for <a href="https://github.com/NotAFlightRisk/selfhosted-templates">Selfhosted Templates</a>, with a page for every app, and how to install it on each platform</i>
<br />
<b>🌐 <a href="https://selfhosted-templates.peng.ly">selfhosted-templates.peng.ly</a></b><br />
</p>

## What's this branch

Just the website. The apps themselves live on [`main`](https://github.com/NotAFlightRisk/selfhosted-templates), and this branch has none of that history, so the two never get in each other's way.

It's all static pages, made from an `apps.json` that `main` builds. Every deploy copies that into `static/` first, along with the files that each platform reads, like `/templates.json` and `/coolify/wallos.yml`. None of them are in this branch. A merge to `main` that changes an app deploys the site too, so there's nothing to do here for a new one.

The words for each platform are in [`copy.ts`](https://github.com/NotAFlightRisk/selfhosted-templates/blob/website/src/lib/server/copy.ts). To add a platform, put its id in `platforms.ts` and its words in there, and it gets a page and a button by itself.

TrueNAS has nowhere to fill in an app's settings, so its file gets filled in on the page. The passwords and keys are made in the browser, and they never get sent anywhere.

---

## Development

You'll need [Node](https://nodejs.org/) 22 or newer.

```bash
git clone -b website git@github.com:NotAFlightRisk/selfhosted-templates.git
cd selfhosted-templates
npm ci
npm run dev
```

Without an `apps.json` in `static/` it uses the one from the live site. To see your own changes to an app or script, run `python scripts/build.py --out <this folder>/static` from `main`.

Then the checks CI runs:

```bash
npm run format:check
npm run check
npm test
npm run build && npm run preview
```

---

## Deploying

It's hosted on [Cloudflare Workers](https://workers.cloudflare.com/), as static files. The only code it runs is [`worker.ts`](https://github.com/NotAFlightRisk/selfhosted-templates/blob/website/src/worker.ts), which gets Runtipi and Umbrel their apps from GitHub when they clone `/runtipi.git` or `/umbrel.git`. Every push to `website` deploys it once the checks pass, and so does a merge to `main` that changes an app. They both use [`deploy.yml`](https://github.com/NotAFlightRisk/selfhosted-templates/blob/main/.github/workflows/deploy.yml) on `main`, which needs `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` in the repo's secrets.

For your own copy, swap the domain in `wrangler.jsonc`, then `npm run build && npx wrangler deploy`. The `build` folder works on any other static host as well, apart from those two URLs. If you want the platform files on it, run `build.py` like above before you build it. The security headers are in `static/_headers`, which only Cloudflare and Netlify read, so anywhere else you'll have to set them yourself.

It builds for [Vercel](https://vercel.com/) too. Import the repo, and since the site isn't on the default branch, set the Ignored Build Step to `test ! -f package.json` so commits to `main` don't try to build it. Then point your domain at the `website` branch.

All the settings are optional, and they're read at build time (the deploy takes them from repo variables, and `SENTRY_AUTH_TOKEN` from secrets):

| Variable                                                          | What it does                                                    |
| ----------------------------------------------------------------- | --------------------------------------------------------------- |
| `PUBLIC_PLAUSIBLE_SCRIPT`                                         | Plausible script URL, for visitor counts                        |
| `PUBLIC_SENTRY_DSN`                                               | Sentry (or Bugsink) DSN, for error reports                      |
| `SENTRY_AUTH_TOKEN`, `SENTRY_URL`, `SENTRY_ORG`, `SENTRY_PROJECT` | Uploads sourcemaps, so those reports have readable stack traces |

Leave them out and the site loads no analytics or error reporting at all.

---

<p align="center">
  <sup><i>Licensed under <a href="../LICENSE">MIT</a>, © <a href="https://github.com/NotAFlightRisk">NotAFlightRisk</a> 2026</i></sup>
</p>
