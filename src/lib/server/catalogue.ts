import { readFile } from 'node:fs/promises';
import { isPlatform } from '#lib/platforms.js';
import { site } from '#lib/site.js';
import type { App, Card, Platform } from '#lib/types.js';

interface Catalogue {
  platforms: Platform[];
  apps: App[];
}

async function get(url: string) {
  const res = await fetch(url, { signal: AbortSignal.timeout(30_000) });
  if (!res.ok) throw new Error(`${url} answered ${res.status}`);
  return res.json();
}

/** What scripts/build.py on main put in static/, or what's live if it's not been run */
async function read(): Promise<Catalogue> {
  const { platforms, apps } = await readFile('static/apps.json', 'utf8').then(
    (text) => JSON.parse(text),
    () => get(`${site.url}/apps.json`)
  );
  return { platforms: platforms.filter(({ id }: { id: string }) => isPlatform(id)), apps };
}

let loaded: Promise<Catalogue> | undefined;
export const catalogue = () => (loaded ??= read());

/** How the main list tells titles apart, so "Super Productivity" is "super-productivity" */
const squash = (title: string) => title.toLowerCase().replace(/[^a-z0-9]/g, '');
const ourRepo = /\/NotAFlightRisk\/(portainer-templates-extras|selfhosted-templates)\b/i;

interface Listed {
  title: string;
  maintainer?: string;
}

/** The apps that the main list took from us */
async function readMainList() {
  const { templates } = (await get(`${site.mainList}/templates.json`)) as { templates: Listed[] };
  const ours = templates.filter(({ maintainer }) => maintainer && ourRepo.test(maintainer));
  return new Set(ours.map(({ title }) => squash(title)));
}

let mainList: Promise<Set<string> | undefined> | undefined;
/** Whether the main list has an app, or undefined if it's not answering */
export const inMainList = async ({ name }: App) =>
  (await (mainList ??= readMainList().catch(() => undefined)))?.has(squash(name));

export const toCard = ({ slug, name, tagline, description, logo, categories, on }: App): Card => ({
  slug,
  name,
  tagline,
  description,
  logo,
  categories,
  missing: Object.keys(on)
    .filter(isPlatform)
    .filter((id) => on[id].skip)
});
