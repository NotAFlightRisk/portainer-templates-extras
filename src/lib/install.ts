import { templateUrls } from '#lib/site.js';
import type { App, Env, Stack, Tab } from '#lib/types.js';

export const envDefault = (env: Env) =>
  env.select?.find((option) => option.default)?.value ?? env.default ?? '';

/** Fields nobody can leave blank, compose's ${VAR:?} */
export function requiredEnv(app: App, stack: Stack) {
  const names = new Set([...stack.compose.matchAll(/\$\{(\w+):\?/g)].map(([, name]) => name));
  return (app.template.env ?? []).filter((env) => names.has(env.name) && !envDefault(env));
}

/** Swaps compose's ${VAR:-default} for its default, as an empty .env would */
export const withDefaults = (text: string) =>
  text.replace(/\$\{\w+(?::?-([^}]*))?[^}]*\}/g, (_, fallback = '') => fallback);

/** The host side of a port mapping, so `127.0.0.1:8080:80/tcp` gives 8080 */
export const hostPort = (mapping: string) => {
  const parts = withDefaults(mapping)
    .replace(/\/\w+$/, '')
    .split(':');
  return parts.at(-2) ?? parts[0];
};

/** The first TCP port published on the host, as UDP and container-only ports aren't the web UI */
export const webPort = ({ services }: Stack) => {
  const web = services
    .flatMap(({ ports }) => ports)
    .find(
      (mapping) =>
        !mapping.endsWith('/udp') &&
        withDefaults(mapping)
          .replace(/\/\w+$/, '')
          .includes(':')
    );
  return web && hostPort(web);
};

/** The Portainer settings tab, shared by the home page and every app */
export function portainerTab(url: string, steps?: string[]): Tab {
  return {
    id: 'portainer',
    label: 'Portainer',
    lang: 'text',
    code: url,
    intro: 'In Portainer, head to Settings --> App Templates, paste this in as the URL and save.',
    steps
  };
}

export const recommendedUrl = (app: App) =>
  app.inMainList ? templateUrls.main : templateUrls.extras;
