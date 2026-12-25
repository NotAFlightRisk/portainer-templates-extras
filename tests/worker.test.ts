import { afterEach, expect, it, vi } from 'vitest';
import worker from '../src/worker.ts';

const SITE = 'https://selfhosted-templates.peng.ly';
const PACKS = ['runtipi', 'umbrel'].map((id) => `${SITE}/${id}.git/git-upload-pack`);
const ASSETS = { fetch: vi.fn(async () => new Response('a page')) };

afterEach(() => vi.unstubAllGlobals());

it.each(PACKS)('hands %s on to our repo, with nothing but what git sent', async (pack) => {
  const github = vi.fn(async () => new Response('the files'));
  vi.stubGlobal('fetch', github);
  const headers = { 'content-encoding': 'gzip', cookie: 'secret' };
  const request = new Request(pack, { method: 'POST', body: 'want these', headers });
  const answer = await worker.fetch(request, { ASSETS });

  expect(await answer.text()).toBe('the files');
  const [url, sent] = github.mock.calls[0] as unknown as [
    string,
    RequestInit & { headers: Headers }
  ];
  expect(url).toBe('https://github.com/NotAFlightRisk/selfhosted-templates/git-upload-pack');
  expect([...sent.headers.keys()]).toEqual(['accept', 'content-encoding', 'content-type']);
  expect(sent.body).toBe(request.body);
});

it('leaves everything else to the static files', async () => {
  const github = vi.fn();
  vi.stubGlobal('fetch', github);
  for (const request of [new Request(PACKS[0]), new Request(`${SITE}/nope`, { method: 'POST' })])
    expect(await (await worker.fetch(request, { ASSETS })).text()).toBe('a page');
  expect(github).not.toHaveBeenCalled();
});
