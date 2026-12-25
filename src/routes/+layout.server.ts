import { catalogue } from '#lib/server/catalogue.js';

export const prerender = true;

export async function load() {
  const { platforms } = await catalogue();
  return { platforms: platforms.map(({ id, name }) => ({ id, name })) };
}
