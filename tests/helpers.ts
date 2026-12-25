import { ids } from '../src/lib/platforms.ts';
import type { App, Platform, Setting } from '../src/lib/types.ts';

export const setting = (name: string, label: string, extra: Partial<Setting> = {}): Setting => ({
  name,
  label,
  help: '',
  how_to_make: '',
  default: '',
  options: {},
  required: false,
  advanced: false,
  secret: false,
  recipe: null,
  url: null,
  ...extra
});

const password = { required: true, recipe: ['hex', '16'] } satisfies Partial<Setting>;
export const settings = [
  setting('ADMIN_PASSWORD', 'Admin password', password),
  setting('KEY', 'Secret key', { required: true, secret: true, recipe: ['base64', '48'] }),
  setting('THING_URL', "Address you'll open it on", { required: true, url: 'full' }),
  setting('PORT', 'Port', { default: '9001' })
];

type Asks = Partial<Record<Platform['id'], string[]>>;

/** An app that every platform has, where asks is what's left to fill in on each of them */
export function app(extra: Partial<App> = {}, asks: Asks = {}): App {
  const on = {} as App['on'];
  for (const id of ids)
    on[id] = {
      skip: null,
      address: null,
      settings: {},
      asks: asks[id] ?? [],
      guide: [],
      file: `file for ${id}`
    };
  return {
    slug: 'thing',
    name: 'Thing',
    tagline: 'Does things',
    description: 'An app that does things.',
    categories: ['Tools'],
    source: 'https://example.com/thing',
    docs: null,
    logo: 'https://example.com/logo.svg',
    web: { port: '9001', path: '/' },
    settings,
    compose: 'services: { thing: { image: example/thing } }',
    env: '',
    on,
    ...extra
  };
}

export const platform = (id: Platform['id'], url: string | null = null): Platform => ({
  id,
  name: id,
  url,
  how_to_add: 'Here --> There'
});
