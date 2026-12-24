import { describe, expect, it } from 'vitest';
import { parse, stringify } from 'yaml';
import { hostPort, withDefaults } from '../src/lib/install.ts';
import { dockerRun } from '../src/lib/server/docker-run.ts';
import { composeFile, envFile, installTabs } from '../src/lib/server/install.ts';
import { readStack, toApp } from '../src/lib/server/templates.ts';
import type { Tab, Template } from '../src/lib/types.ts';

const wallos: Template = {
  type: 1,
  title: 'Wallos',
  name: 'wallos',
  description: 'Subscription tracker. Source: https://github.com/ellite/wallos',
  categories: ['Finance'],
  platform: 'linux',
  logo: 'https://example.com/wallos.png',
  note: 'Open it on <code>8282</code>',
  restart_policy: 'no',
  image: 'bellamy/wallos:latest',
  ports: ['8282:80/tcp', '5353:53/udp'],
  volumes: [{ container: '/var/www/html/db' }, { container: '/srv/db' }, { container: '/' }],
  env: [
    { name: 'TZ', label: 'Timezone', default: 'Europe/London' },
    {
      name: 'MODE',
      label: 'Mode',
      select: [
        { text: 'Fast', value: 'fast' },
        { text: 'Slow', value: 'slow', default: true }
      ]
    }
  ]
};

const etherpad: Template = {
  ...wallos,
  type: 3,
  title: 'Etherpad',
  name: 'etherpad',
  image: undefined,
  ports: undefined,
  volumes: undefined,
  repository: { url: 'https://github.com/x/y', stackfile: 'apps/etherpad/compose.yml' },
  env: [
    { name: 'ADMIN_PASSWORD', label: 'Admin password (required)' },
    { name: 'API_KEY', label: 'API key (secret, required)' },
    { name: 'TITLE', label: 'Pad title (optional)' },
    { name: 'NOTE', label: 'Note' },
    { name: 'DB_USER', label: 'Database user', default: 'etherpad' },
    { name: 'PORT', label: 'Port', default: '9001' }
  ]
};

describe('compose file for a container', () => {
  const file = parse(composeFile(wallos), { version: '1.1' });
  const service = file.services.wallos;

  it('keeps every setting as a string, so compose reads it the way Portainer would', () => {
    expect(service.restart).toBe('no');
    expect(service.ports).toEqual(['8282:80', '5353:53/udp']);
    expect(service.environment).toEqual({ TZ: '${TZ:-Europe/London}', MODE: '${MODE:-slow}' });
  });

  it('names each volume after the app and declares it', () => {
    expect(service.volumes).toEqual([
      'wallos-db:/var/www/html/db',
      'wallos-db-2:/srv/db',
      'wallos-data:/'
    ]);
    expect(Object.keys(file.volumes)).toEqual(['wallos-db', 'wallos-db-2', 'wallos-data']);
  });
});

describe('docker run', () => {
  const service = {
    image: 'etherpad/etherpad:3',
    restart: 'unless-stopped',
    init: true,
    user: '1000:1000',
    entrypoint: ['sh', '-c'],
    command: ['echo "$$HOME" && exec run', "it's"],
    ports: ['${PORT:-9001}:9001'],
    environment: {
      DB_USER: '${DB_USER:-etherpad}',
      TITLE: '${TITLE:-}',
      LOGIN: 'admin:${ADMIN_PASSWORD:?Set a password}$$',
      SIGNUPS: '${SIGNUPS:-on or off}',
      ONLY_IF_SET: null
    },
    volumes: ['etherpad-data:/data'],
    healthcheck: { test: ['CMD', 'true'] }
  };
  const run = (extra = {}, others = {}) => {
    const compose = stringify({ services: { etherpad: { ...service, ...extra }, ...others } });
    return dockerRun(toApp(etherpad, false), readStack(compose));
  };

  it('has a flag for everything in the compose file, with the defaults filled in', () => {
    expect(run()?.split(' \\\n  ')).toEqual([
      "ADMIN_PASSWORD=''\ndocker run -d",
      '--name etherpad',
      '--restart unless-stopped',
      '--init',
      '--user 1000:1000',
      '--entrypoint sh',
      '-p 9001:9001',
      '-e DB_USER=etherpad',
      '-e TITLE=',
      '-e "LOGIN=admin:${ADMIN_PASSWORD:?}\\$"',
      "-e 'SIGNUPS=on or off'",
      '-v etherpad-data:/data',
      `etherpad/etherpad:3 -c 'echo "$HOME" && exec run' 'it'\\''s'`
    ]);
  });

  it("isn't offered when it would leave something out", () => {
    expect(run({ shm_size: '1gb' })).toBeUndefined();
    expect(run({ command: 'serve "two words"' })).toBeUndefined();
    expect(run({ environment: ['DB_USER=etherpad'] })).toBeUndefined();
    expect(run({ ports: [{ target: 80, published: 80, host_ip: '127.0.0.1' }] })).toBeUndefined();
    expect(run({}, { db: { image: 'postgres:18' } })).toBeUndefined();
  });
});

describe('ports', () => {
  it('reads the host side, through compose defaults and bind addresses', () => {
    expect(hostPort('8282:80/tcp')).toBe('8282');
    expect(hostPort('${PORT:-9001}:9001')).toBe('9001');
    expect(hostPort('127.0.0.1:8080:80')).toBe('8080');
    expect(hostPort('3000')).toBe('3000');
  });

  it('blanks variables with no default, like an empty .env does', () => {
    expect(withDefaults('${A:?set it} ${B} ${C-x} ${D:+y}')).toBe('  x ');
  });
});

describe('install tabs', () => {
  const one = [
    'services:',
    '  etherpad:',
    '    image: etherpad/etherpad:3',
    '    ports: ["${PORT:-9001}:9001"]',
    '    environment:',
    '      ADMIN_PASSWORD: ${ADMIN_PASSWORD:?Set a password}',
    '      API_KEY: ${API_KEY:?}',
    '      TITLE: ${TITLE:-}',
    '      NOTE: ${NOTE?}',
    '      DB_USER: ${DB_USER:?}'
  ].join('\n');
  const stack = readStack(`${one}\n  db:\n    image: postgres:18`);

  it('recommends the main list only for apps that are in it', () => {
    const wallosStack = readStack(composeFile(wallos));
    const [ours] = installTabs(toApp(wallos, false), wallosStack);
    const [main] = installTabs(toApp(wallos, true), wallosStack);
    expect(ours.code).toContain('NotAFlightRisk/portainer-templates-extras');
    expect(main.code).toContain('Lissy93/portainer-templates');
  });

  it('asks only for the fields compose refuses to start without', () => {
    const [portainer] = installTabs(toApp(etherpad, false), stack);
    expect(portainer.steps?.[1]).toBe(
      'Fill in Admin password and API key (secret). Everything else can stay as it is.'
    );
    expect(portainer.steps?.[2]).toContain('`http://<your-server>:9001` in a browser');
  });

  it('ends on docker run for one service, and the commands to fetch the file for more', () => {
    const labels = (tabs: Tab[]) => tabs.map(({ label }) => label);
    const single = installTabs(toApp(etherpad, false), readStack(one));
    expect(labels(single)).toEqual(['Portainer', 'compose.yml', '.env', 'docker run']);
    const several = installTabs(toApp(etherpad, false), stack);
    expect(labels(several)).toEqual(['Portainer', 'compose.yml', '.env', 'terminal']);
    expect(several.at(-1)?.code).toContain('/apps/etherpad/compose.yml');
  });

  it('leaves a gap in the .env file for anything without a default', () => {
    expect(envFile(etherpad.env ?? [])).toContain('# Admin password (required)\nADMIN_PASSWORD=');
  });
});
