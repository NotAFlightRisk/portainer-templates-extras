import { parse } from 'yaml';
import { envDefault, requiredEnv } from '#lib/install.js';
import type { App, Stack } from '#lib/types.js';

interface Service {
  image: string;
  restart?: string;
  init?: boolean;
  user?: string;
  entrypoint?: string[];
  command?: string[];
  extra_hosts?: string[];
  ports?: string[];
  volumes?: string[];
  environment?: Record<string, string | number | null>;
  healthcheck?: object;
}

export const shellSafe = /^[\w@%+=:,./-]+$/;
const quote = (value: string) =>
  shellSafe.test(value) ? value : `'${value.replaceAll("'", `'\\''`)}'`;

/** Compose's long forms can say things a flag can't, like a read-only mount */
const isShort = (list: unknown[]) =>
  Array.isArray(list) && list.every((item) => typeof item !== 'object');

/** A one-service compose file as one command, or nothing if there's no flag for something in it */
export function dockerRun(app: App, stack: Stack) {
  const { services } = parse(stack.compose, { merge: true }) as {
    services: Record<string, Service>;
  };
  const [service, ...others] = Object.values(services);
  const {
    image,
    restart,
    init,
    user,
    entrypoint = [],
    command = [],
    extra_hosts: hosts = [],
    ports = [],
    volumes = [],
    environment = {},
    healthcheck: _onlyForShow,
    ...unsupported
  } = service;
  const short = [entrypoint, command, hosts, ports, volumes].every(isShort);
  if (others.length || !short || Array.isArray(environment) || Object.keys(unsupported).length)
    return;

  const defaults = new Map(app.template.env?.map((env) => [env.name, envDefault(env)]));
  const blanks = requiredEnv(app, stack).map(({ name }) => name);

  /** One argument with its defaults filled in. A blank stays as ${VAR:?}, so the shell refuses it */
  const arg = (value: unknown) => {
    const parts = String(value)
      .split(/(\$\$|\$\{[^}]*\})/)
      .map((part) => {
        const [, name, fallback = ''] = /^\$\{(\w+)(?::?-([^}]*))?/.exec(part) ?? [];
        if (blanks.includes(name)) return { blank: `\${${name}:?}` };
        if (name) return { text: defaults.get(name) ?? fallback };
        return { text: part === '$$' ? '$' : part };
      });
    if (!parts.some(({ blank }) => blank)) return quote(parts.map(({ text }) => text).join(''));
    const inner = parts.map(({ blank, text = '' }) => blank ?? text.replace(/[\\"$`]/g, '\\$&'));
    return `"${inner.join('')}"`;
  };

  const [binary, ...rest] = entrypoint;
  const flags = [
    `--name ${app.slug}`,
    restart && `--restart ${restart}`,
    init && '--init',
    user && `--user ${arg(user)}`,
    binary && `--entrypoint ${arg(binary)}`,
    ...hosts.map((host) => `--add-host ${arg(host)}`),
    ...ports.map((mapping) => `-p ${arg(mapping)}`),
    ...Object.entries(environment)
      .filter(([, value]) => value !== null)
      .map((pair) => `-e ${arg(pair.join('='))}`),
    ...volumes.map((volume) => `-v ${arg(volume)}`)
  ].filter(Boolean);
  const run = ['docker run -d', ...flags, [image, ...rest, ...command].map(arg).join(' ')];
  return [...blanks.map((name) => `${name}=''`), run.join(' \\\n  ')].join('\n');
}
