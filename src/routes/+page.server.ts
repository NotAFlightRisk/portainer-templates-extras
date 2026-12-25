import { catalogue, toCard } from '#lib/server/catalogue.js';
import { copy } from '#lib/server/copy.js';
import { listed, platformPanel } from '#lib/server/panels.js';

export async function load() {
  const { apps, platforms } = await catalogue();
  return {
    apps: apps.map(toCard),
    names: listed(platforms.map(({ name }) => name)),
    panels: platforms.map((platform) => platformPanel(platform, apps)),
    table: platforms.map(({ id, name }) => {
      const { adding, secrets } = copy[id];
      const total = apps.filter(({ on }) => !on[id].skip).length;
      return { id, name, total, adding, secrets };
    })
  };
}
