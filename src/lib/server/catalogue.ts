import { readFile } from 'node:fs/promises';
import { isPlatform } from '#lib/platforms.js';
import { site } from '#lib/site.js';
import type { App, Card, Listing, Platform } from '#lib/types.js';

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
const ourRepo = /\/NotAFlightRisk\/(portainer-templates-extras|selfhosted-templates)\b/i;

interface Listed {
  title: string;
  maintainer?: string | null;
}

interface MainList {
  ours: Set<string>;
  all: Set<string>;
}

const titles = (list: Listed[]) =>
  new Set(list.map(({ title }) => squash(title.replace(suffix, ''))));

async function readMainList(): Promise<MainList> {
  const { templates } = (await get(`${site.mainList}/templates.json`)) as { templates: Listed[] };
  const ours = templates.filter(({ maintainer }) => maintainer && ourRepo.test(maintainer));
  return { ours: titles(ours), all: titles(templates) };
}

let mainList: Promise<MainList | undefined> | undefined;
/** Whose copy of an app the main list has, or undefined if it's not answering */
export async function inMainList({ name }: App): Promise<Listing | undefined> {
  const list = await (mainList ??= readMainList().catch(() => undefined));
  if (!list) return;
  const title = squash(name);
  if (list.ours.has(title)) return 'ours';
  return list.all.has(title) ? 'theirs' : 'none';
}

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
