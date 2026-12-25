import type { PlatformId } from '#lib/platforms.js';

/** A setting from an app's compose file, with how to fill it in */
export interface Setting {
  name: string;
  label: string;
  help: string;
  how_to_make: string;
  default: string;
  options: Record<string, string>;
  required: boolean;
  advanced: boolean;
  secret: boolean;
  recipe: [kind: 'hex' | 'base64', size: string] | null;
  url: 'full' | 'host' | null;
}

/** What's different about an app on one platform. The file's only there if you paste that in */
export interface OnPlatform {
  /** Why it won't work there, if it won't */
  skip: string | null;
  /** Where the app ends up, if it's not on its usual port of your server */
  address: string | null;
  settings: Record<string, { name: string; default: string }>;
  asks: string[];
  guide: string[];
  file: string | null;
}

export interface App {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  categories: string[];
  source: string;
  docs: string | null;
  logo: string;
  web: { port: string | null; path: string };
  settings: Setting[];
  compose: string;
  env: string;
  on: Record<PlatformId, OnPlatform>;
}

type Basics = 'slug' | 'name' | 'tagline' | 'description' | 'logo' | 'categories';

/** Whose copy of an app the main list has */
export type Listing = 'ours' | 'theirs' | 'none';

/** An app in the list, and the platforms that it won't work on */
export type Card = Pick<App, Basics> & { missing: PlatformId[] };

export interface Platform {
  id: PlatformId;
  name: string;
  url: string | null;
  how_to_add: string | null;
}

export interface Service {
  name: string;
  image?: string;
  ports: string[];
  volumes: string[];
}

export interface Stack {
  services: Service[];
  images: string[];
  volumes: string[];
}

export type Lang = 'yaml' | 'shell' | 'env' | 'text';

export interface Tab {
  id: string;
  label: string;
  intro?: string;
  lang?: Lang;
  code?: string;
  html?: string;
  steps?: string[];
  notes?: string[];
}

/** Everything to do on one platform, for its own page or for one app */
export interface Panel {
  id: PlatformId;
  name: string;
  tabs: Tab[];
}

/** Something that's the same on a few platforms, whose ids are in `on` */
export interface Shared<Value> {
  on: string;
  value: Value;
}
