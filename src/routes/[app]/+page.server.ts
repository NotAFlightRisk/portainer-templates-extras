import { error } from '@sveltejs/kit';
import { catalogue, inMainList, toCard } from '#lib/server/catalogue.js';
import { copy } from '#lib/server/copy.js';
import { addressOn, appPanel, asked, filledBy } from '#lib/server/panels.js';
import { readStack } from '#lib/server/stack.js';
import type { PlatformId } from '#lib/platforms.js';
import type { App, Shared } from '#lib/types.js';

export const entries = async () => (await catalogue()).apps.map(({ slug }) => ({ app: slug }));

/** Puts platforms together where they'd all show the same thing */
function shared<Value>(ids: PlatformId[], pick: (id: PlatformId) => Value): Shared<Value>[] {
  const groups = Map.groupBy(ids, (id) => JSON.stringify(pick(id)));
  return [...groups.values()].map((group) => ({ on: group.join(' '), value: pick(group[0]) }));
}

export async function load({ params }) {
  const { apps, platforms } = await catalogue();
  const app = apps.find(({ slug }) => slug === params.app);
  if (!app) error(404, "That app isn't in the list");

  const ids = platforms.map(({ id }) => id);
  const works = ids.filter((id) => !app.on[id].skip);
  const listed = await inMainList(app);
  const settings = app.settings
    .filter(({ advanced }) => !advanced)
    .map((setting) => {
      const { label, help, options, how_to_make } = setting;
      const there = (id: PlatformId) => app.on[id].settings[setting.name];
      const on = ids.filter(there);
      return {
        label,
        help,
        options: Object.keys(options),
        how_to_make,
        on: on.join(' '),
        names: shared(on, (id) => there(id).name),
        starts: shared(on, (id) => ({
          by: filledBy(setting, app, id),
          value: there(id).default
        }))
      };
    })
    .filter(({ on }) => on);
  const withSettings = ids.filter((id) => settings.some(({ on }) => on.split(' ').includes(id)));

  const alike = (other: App) => other.categories.filter((c) => app.categories.includes(c)).length;
  const related = apps
    .filter((other) => other !== app)
    .toSorted((a, b) => alike(b) - alike(a))
    .slice(0, 4);

  const { slug, name, description, categories, source, docs, logo, web } = app;
  return {
    app: { slug, name, description, categories, source, docs, logo, web },
    listed,
    panels: platforms.map((platform) => appPanel(app, platform, listed)),
    truenasAsks: asked(app, 'truenas'),
    works: works.join(' '),
    guides: shared(works, (id) => app.on[id].guide),
    settings,
    whereSettings: shared(withSettings, (id) => copy[id].settings ?? ''),
    opens: shared(ids, (id) => ({
      address: addressOn(app, id),
      fixed: Boolean(app.on[id].address)
    })),
    stack: readStack(app.compose),
    related: related.map(toCard)
  };
}
