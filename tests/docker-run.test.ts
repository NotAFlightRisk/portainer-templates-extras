import { describe, expect, it } from 'vitest';
import { stringify } from 'yaml';
import { dockerRun } from '../src/lib/server/docker-run.ts';
import { app, setting } from './helpers.ts';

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
    const settings = [setting('ADMIN_PASSWORD', 'Admin password', { required: true })];
    return dockerRun(app({ slug: 'etherpad', compose, settings }));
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
