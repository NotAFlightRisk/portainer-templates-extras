import { readFile } from 'node:fs/promises';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { site } from '../src/lib/site.ts';
import { app, platform } from './helpers.ts';

vi.mock('node:fs/promises');

const apps = [app({ name: 'Super Productivity' }), app({ name: 'Wallos' })];
const live = { apps, platforms: [platform('portainer'), { ...platform('coolify'), id: 'newer' }] };

/** The module keeps what it's read, so each test gets its own */
async function load(mainList: Response) {
  vi.stubGlobal('fetch', async (url: string) =>
    url === `${site.url}/apps.json` ? Response.json(live) : mainList
  );
  vi.resetModules();
  return import('../src/lib/server/catalogue.ts');
}

beforeEach(() => void vi.mocked(readFile).mockRejectedValue(new Error('not built')));
afterEach(() => vi.unstubAllGlobals());

describe('the list of apps', () => {
  it('comes from the live site if it has not been built here', async () => {
    const { catalogue } = await load(new Response());
    expect((await catalogue()).apps).toHaveLength(2);
  });

  it('comes from the build if there is one', async () => {
    vi.mocked(readFile).mockResolvedValue(JSON.stringify({ apps: [apps[0]], platforms: [] }));
    const { catalogue } = await load(new Response());
    expect((await catalogue()).apps).toHaveLength(1);
  });

  it('leaves out any platform that has no page yet', async () => {
    const { catalogue } = await load(new Response());
    expect((await catalogue()).platforms.map(({ id }) => id)).toEqual(['portainer']);
  });
});

describe("an app's card", () => {
  it("has the platforms that it won't work on, if they have a page", async () => {
    const { toCard } = await load(new Response());
    const thing = app();
    thing.on.casaos.skip = 'it needs a password';
    Object.assign(thing.on, { newer: thing.on.casaos });
    expect(toCard(thing).missing).toEqual(['casaos']);
  });
});

describe('which apps the main list has', () => {
  const found = async (mainList: Response) => {
    const { inMainList } = await load(mainList);
    return Promise.all(apps.map(inMainList));
  };

  it.each(['portainer-templates-extras', 'selfhosted-templates'])(
    'knows its own from this repo, as %s',
    async (repo) => {
      const templates = [
        { title: 'super-productivity', maintainer: `https://github.com/NotAFlightRisk/${repo}/` },
        { title: 'Wallos', maintainer: 'https://github.com/someone-else/templates/' }
      ];
      expect(await found(Response.json({ templates }))).toEqual(['ours', 'theirs']);
    }
  );

  it('ignores the type on the end of a title', async () => {
    const templates = [{ title: 'super-productivity (stack)' }, { title: 'Wallos Lite' }];
    expect(await found(Response.json({ templates }))).toEqual(['theirs', 'none']);
  });

  it('is left open if it is down', async () => {
    expect(await found(new Response('nope', { status: 503 }))).toEqual([undefined, undefined]);
  });
});
