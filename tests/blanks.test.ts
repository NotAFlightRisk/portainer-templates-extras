import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { address, fill, make } from '../src/lib/blanks.ts';
import { escape, highlight } from '../src/lib/highlight.ts';

const file = [
  'environment:',
  '  PASSWORD: "${PASSWORD:?}"',
  '  DATABASE: "mysql://thing:${PASSWORD:?}@db"',
  '  ADDRESS: "${THING_URL:-http://localhost:9001}"',
  '  HOME: "$${HOME}"'
].join('\n');

/** What the container gets, once compose has turned each $$ back into a $ */
const read = (text: string) =>
  JSON.parse(JSON.stringify(parse(text).environment).replaceAll('$$', '$'));

describe('filling in a file', () => {
  it.each(['hunter2', 'a"b', 'back\\slash', '$HOME ${X} $$', '# no: "comment"'])(
    'gets %s to the app exactly as it was typed',
    (password) => {
      const { PASSWORD, DATABASE } = read(fill(file, { PASSWORD: password }));
      expect(PASSWORD).toBe(password);
      expect(DATABASE).toBe(`mysql://thing:${password}@db`);
    }
  );

  it('leaves a blank until there is something to go in it', () => {
    expect(fill(file, { PASSWORD: '', OTHER: 'x' })).toBe(file);
  });

  it('never takes an escaped $ for a blank', () => {
    expect(fill(file, { HOME: '/root' })).toContain('HOME: "$${HOME}"');
  });

  it('keeps whatever is typed as text on the page', () => {
    const html = fill(highlight(file, 'yaml'), { PASSWORD: '<img src=x>' }, escape);
    expect(html).toContain('<span class="var">&lt;img src=x&gt;</span>');
    expect(html).not.toContain('<img');
  });
});

describe('an address', () => {
  const full = { url: 'full', default: '' } as const;

  it.each([
    ['http://192.168.1.20:9001', 'http://192.168.1.20:9001'],
    [' 192.168.1.20:9001/ ', 'http://192.168.1.20:9001'],
    ['HTTPS://Thing.Example.com/Apps/', 'https://thing.example.com/Apps'],
    ['', '']
  ])('typed as %j becomes %j', (typed, expected) => {
    expect(address(typed, full)).toBe(expected);
  });

  it('ends in a slash if the default does', () => {
    expect(address('nas:80', { ...full, default: 'http://localhost/' })).toBe('http://nas:80/');
  });

  it('is left alone when the app only wants the host', () => {
    expect(address('nas.local,10.0.0.2', { url: 'host', default: '' })).toBe('nas.local,10.0.0.2');
  });
});

describe('a new secret', () => {
  it('is as long as openssl would make it', () => {
    expect(make(['hex', '16'])).toMatch(/^[0-9a-f]{32}$/);
    expect(atob(make(['base64', '48']))).toHaveLength(48);
  });

  it('is never the same twice', () => {
    expect(make(['hex', '32'])).not.toBe(make(['hex', '32']));
  });
});
