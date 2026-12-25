import { error } from '@sveltejs/kit';
import { catalogue } from '#lib/server/catalogue.js';
import { copy, say } from '#lib/server/copy.js';
import { asked, listed, platformPanel } from '#lib/server/panels.js';
import type { App, Setting } from '#lib/types.js';

/** What a few apps are called, and how many more there are */
function names(apps: App[]) {
  const shown = apps.length > 7 ? apps.slice(0, 5) : apps;
  const rest = apps.length - shown.length;
  return listed([...shown.map(({ name }) => name), ...(rest ? [`${rest} more`] : [])]);
}

const notThere = (why: string, apps: App[]) =>
  apps.length > 1
    ? `${names(apps)} aren't on there, as ${why.replace(/^it /, 'each of them ')}.`
    : `${names(apps)} isn't on there, as ${why}.`;

export const entries = async () =>
  (await catalogue()).platforms.map(({ id }) => ({ platform: id }));

export async function load({ params }) {
  const { apps, platforms } = await catalogue();
  const platform = platforms.find(({ id }) => id === params.platform);
  if (!platform) error(404, "That platform isn't one we do");

  const { id, name } = platform;
  const { heading, lead, know, made, form } = copy[id];
  const here = apps.filter(({ on }) => !on[id].skip);
  const missing = Map.groupBy(apps, ({ on }) => on[id].skip ?? '');
  missing.delete('');
  const cantMake = ({ secret, recipe }: Setting) => !form || secret || !recipe;
  const byHand = made ? here.filter((app) => asked(app, id).some(cantMake)) : [];
  const exceptions = [...missing].map(([why, apps]) => notThere(why, apps));
  if (byHand.length)
    exceptions.unshift(
      `${names(byHand)} ${byHand.length > 1 ? 'each need' : 'needs'} a key that ${name} can't make, so you'll have to fill that in yourself.`
    );

  return {
    id: params.platform,
    name,
    heading,
    lead: say(lead, { total: here.length }),
    know: [...know, ...exceptions],
    apps: here.map(({ slug, name, logo }) => ({ slug, name, logo })),
    panel: platformPanel(platform, here)
  };
}
