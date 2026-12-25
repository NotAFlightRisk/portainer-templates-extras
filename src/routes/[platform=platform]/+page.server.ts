import { error } from '@sveltejs/kit';
import { catalogue } from '#lib/server/catalogue.js';
import { copy, say } from '#lib/server/copy.js';
import { asked, listed, platformPanel } from '#lib/server/panels.js';

export const entries = async () =>
  (await catalogue()).platforms.map(({ id }) => ({ platform: id }));

export async function load({ params }) {
  const { apps, platforms } = await catalogue();
  const platform = platforms.find(({ id }) => id === params.platform);
  if (!platform) error(404, "That platform isn't one we do");

  const { id, name } = platform;
  const { heading, lead, know, made } = copy[id];
  const byHand = made ? apps.filter((app) => asked(app, id).length).map((app) => app.name) : [];
  const exceptions = byHand.length
    ? [
        `${listed(byHand)} ${byHand.length > 1 ? 'each need' : 'needs'} a key that ${name} can't make, so you'll have to fill that in yourself.`
      ]
    : [];
  return {
    id: params.platform,
    name,
    heading,
    lead: say(lead, { total: apps.length }),
    know: [...know, ...exceptions],
    apps: apps.map(({ slug, name, logo }) => ({ slug, name, logo })),
    panel: platformPanel(platform, apps)
  };
}
