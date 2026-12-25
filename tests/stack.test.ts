import { describe, expect, it } from 'vitest';
import { readStack, withDefaults } from '../src/lib/server/stack.ts';

describe('readStack', () => {
  const { services, images, volumes } = readStack(
    [
      'x-app: &app',
      '  image: example/app:${APP_VERSION:-2}',
      'services:',
      '  web:',
      '    <<: *app',
      "    ports: ['${WEB_PORT:-8080}:80']",
      '  worker:',
      '    <<: *app',
      '  db:',
      '    image: postgres:18',
      '    volumes: [app-db:/data, { type: volume, source: app-wal, target: /wal }]',
      'volumes: { app-db: , app-wal: }'
    ].join('\n')
  );

  it('follows merge keys and fills in image defaults', () => {
    expect(services.map(({ name, image }) => [name, image])).toEqual([
      ['web', 'example/app:2'],
      ['worker', 'example/app:2'],
      ['db', 'postgres:18']
    ]);
  });

  it('lists an image two services share once', () => {
    expect(images).toEqual(['example/app:2', 'postgres:18']);
  });

  it('reads volumes in either spelling', () => {
    expect(services[2].volumes).toEqual(['app-db:/data', 'app-wal:/wal']);
    expect(volumes).toEqual(['app-db', 'app-wal']);
  });
});

it('blanks variables with no default, like an empty .env does', () => {
  expect(withDefaults('${A:?set it} ${B} ${C-x} ${D:+y}')).toBe('  x ');
});
