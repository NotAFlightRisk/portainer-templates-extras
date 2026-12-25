import { describe, expect, it } from 'vitest';
import { addressOn, appPanel, filledBy, platformPanel } from '../src/lib/server/panels.ts';
import { app, platform, settings } from './helpers.ts';
import type { Listing } from '../src/lib/types.ts';

const everything = ['ADMIN_PASSWORD', 'KEY', 'THING_URL'];
const list = platform('portainer', 'https://example.com/templates.json');

describe('the steps for an app', () => {
  it('say what to fill in, where, and what to open', () => {
    const thing = app({ web: { port: '9001', path: '/admin' } }, { portainer: everything });
    const [tab] = appPanel(thing, list).tabs;
    expect(tab.code).toBe('https://example.com/templates.json');
    expect(tab.steps).toEqual([
      'Open App Templates and pick Thing.',
      "On the form, fill in the admin password, secret key and address you'll open it on. There's a command for each password and key in the settings below.",
      'Hit `Deploy the stack`, and open `http://<your-host>:9001/admin`.'
    ]);
  });

  it("send you to an app's own address, if a platform puts it on another port", () => {
    const thing = app({ web: { port: '9001', path: '/admin' } });
    thing.on.umbrel.address = 'http://umbrel.local:29001';
    const [tab] = appPanel(thing, platform('umbrel', 'https://example.com/umbrel.git')).tabs;
    expect(tab.steps?.[2]).toBe('Hit `Install`, and open `http://umbrel.local:29001/admin`.');
  });

  it('have the command to make a password, if there is only one', () => {
    const [tab] = appPanel(app({}, { portainer: ['ADMIN_PASSWORD'] }), list).tabs;
    expect(tab.steps?.[1]).toBe(
      'On the form, fill in the admin password. You can make one with `openssl rand -hex 16`.'
    );
  });

  it('leave out whatever the platform makes itself', () => {
    const coolify = platform('coolify');
    const step = (thing = app()) => appPanel(thing, coolify).tabs[0].steps?.[1];
    expect(step()).toContain('are made for you');
    expect(step(app({}, { coolify: ['KEY'] }))).toMatch(
      /fill in the secret key.*The rest are made/
    );
    expect(step(app({ settings: [settings[3]] }))).toBe(
      "There's nothing that you have to fill in."
    );
  });

  it("don't say that a key was made if it's still on the form", () => {
    const thing = app();
    const [, key] = settings;
    expect(filledBy(key, thing, 'runtipi')).toBe('them');
    thing.on.runtipi.settings.KEY = { name: 'KEY', default: '' };
    expect(filledBy(key, thing, 'runtipi')).toBeNull();
  });

  it("say why it won't work on a platform, and nothing about installing it", () => {
    const thing = app();
    thing.on.runtipi.skip = 'it needs a volume';
    const { tabs } = appPanel(thing, platform('runtipi', 'https://example.com/runtipi.git'));
    expect(tabs).toEqual([
      {
        id: 'runtipi',
        label: 'Not on runtipi',
        intro: "Thing won't work on runtipi, as it needs a volume.",
        notes: ['Pick another platform, or run it with Docker Compose.']
      }
    ]);
  });

  it('only mention the main list to Portainer users, for apps that are in it', () => {
    const note = (listing: Listing, to = list) => appPanel(app(), to, listing).tabs[0].notes?.[0];
    expect(note('ours')).toContain('skip the URL');
    expect(note('theirs')).toContain("you'll need our URL");
    expect(note('none')).toBeUndefined();
    expect(note('ours', platform('arcane', 'https://example.com'))).toBeUndefined();
  });

  it('only name the passwords and keys in the command, and not an address', () => {
    const [tab] = appPanel(app({}, { portainer: ['KEY', 'THING_URL'] }), list).tabs;
    expect(tab.steps?.[1]).toBe(
      "On the form, fill in the secret key and address you'll open it on. You can make the secret key with `openssl rand -base64 48`."
    );
  });

  it('tell TrueNAS users what is filled in, and what to save', () => {
    const intro = (...truenas: string[]) =>
      appPanel(app({}, { truenas }), platform('truenas')).tabs[0].intro;
    expect(intro(...everything)).toBe(
      'The admin password and secret key are already filled in. Type in the address before you copy the file. Save the admin password somewhere, or type in your own.'
    );
    expect(intro('KEY')).toBe('The secret key is already filled in.');
    expect(intro()).toBe("There's nothing that you have to fill in.");
  });

  it('give TrueNAS a name that it will take', () => {
    const step = (slug: string) => {
      const [tab] = appPanel(app({ slug }), platform('truenas')).tabs;
      return tab.steps?.[0];
    };
    expect(step('thing')).toContain('call it `thing`');
    expect(step('2fauth')).toContain('call it `app-2fauth`');
  });

  it('end on docker run, unless it takes more than one container', () => {
    const labels = (compose: string) =>
      appPanel(app({ compose }), platform('docker-compose')).tabs.map(({ label }) => label);
    const one = 'services: { thing: { image: example/thing } }';
    const two = 'services: { thing: { image: example/thing }, db: { image: postgres } }';
    expect(labels(one)).toEqual(['compose.yml', '.env', 'terminal', 'docker run']);
    expect(labels(two)).toEqual(['compose.yml', '.env', 'terminal']);
  });
});

describe('where an app opens', () => {
  it('is on your server, unless a platform moves it or gives it a domain', () => {
    const thing = app();
    thing.on.umbrel.address = 'http://umbrel.local:29001';
    expect(addressOn(thing, 'portainer')).toBe('http://<your-host>:9001');
    expect(addressOn(thing, 'umbrel')).toBe('http://umbrel.local:29001');
    expect(addressOn(thing, 'caprover')).toBeNull();
  });

  it("isn't a domain on a platform that it won't work on", () => {
    const thing = app();
    thing.on.caprover.skip = 'it has to run as a certain user';
    expect(addressOn(thing, 'caprover')).toBe('http://<your-host>:9001');
  });
});

describe('the steps for a platform', () => {
  it('start from the URL, or from an app if there is not one', () => {
    const [withUrl] = platformPanel(list, [app()]).tabs;
    const [without] = platformPanel(platform('truenas'), [app()]).tabs;
    expect(withUrl.code).toBe('https://example.com/templates.json');
    expect(without.code).toBeUndefined();
    expect(without.steps?.[0]).toBe("Pick one of the apps, and copy the file that's on its page.");
  });

  it("don't mention passwords if there's nowhere to fill them in", () => {
    const casaos = platform('casaos', 'https://example.com/casaos.zip');
    expect(platformPanel(casaos, [app()]).tabs[0].steps).toEqual([
      'Find an app in the App Store.',
      'Hit `Install`, then `Next Steps`.'
    ]);
  });
});
