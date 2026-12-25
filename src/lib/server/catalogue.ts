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
/** It adds these when it has two of the same app */
const suffix = /\s*\((container|stack|swarm|edge)\)$/i;

/** Every app in the main list, whoever it came from */
async function readMainList() {
  const { templates } = (await get(`${site.mainList}/templates.json`)) as {
    templates: { title: string }[];
  };
  return new Set(templates.map(({ title }) => squash(title.replace(suffix, ''))));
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
