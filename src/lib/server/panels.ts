import { copy, say } from '#lib/server/copy.js';
import { dockerRun } from '#lib/server/docker-run.js';
import { site } from '#lib/site.js';
import type { PlatformId } from '#lib/platforms.js';
import type { App, Listing, Panel, Platform, Setting, Tab } from '#lib/types.js';

const and = new Intl.ListFormat('en-GB', { type: 'conjunction' });
export const listed = (words: string[]) => and.format(words);

/** A label as it'd read halfway through a sentence */
const inline = (label: string) =>
  /^.[a-z]/.test(label) ? label[0].toLowerCase() + label.slice(1) : label;

export const asked = ({ settings, on }: App, id: PlatformId) =>
  settings.filter(({ name }) => on[id].asks.includes(name));

/** Who fills in a setting on a platform, if it can't be left alone */
export function filledBy(
  { name, required, secret, url, default: fallback }: Setting,
  { on }: App,
  id: PlatformId
) {
  if (on[id].asks.includes(name)) return 'you';
  const { made, form } = copy[id];
  if (!made || (form && on[id].settings[name])) return null;
  return required || secret || (url && fallback) ? 'them' : null;
}

const needs = (settings: Setting[]) => listed(settings.map(({ label }) => inline(label)));

const sentences = (...parts: (string | false | undefined)[]) => parts.filter(Boolean).join(' ');

/** Where to open an app on a platform, or null if it puts it on a domain */
export const addressOn = ({ web, on }: App, id: PlatformId) =>
  copy[id].domain && !on[id].skip ? null : (on[id].address ?? `http://<your-host>:${web.port}`);

/** The commands to install an app without a platform */
const terminal = (app: App) =>
  [
    `mkdir ${app.slug} && cd ${app.slug}`,
    `curl -O ${site.url}/${app.slug}/compose.yml`,
    `curl -o .env ${site.url}/${app.slug}/example.env`,
    `${asked(app, 'docker-compose').length ? 'nano .env && ' : ''}docker compose up -d`
  ].join('\n');

function paste({ id, how_to_add }: Platform, named = 'give it a name') {
  return say(copy[id].paste ?? '', { where: how_to_add ?? '', named });
}

function platformTab(platform: Platform, apps: App[]): Tab {
  const { id, name, url } = platform;
  const { label, pick = '', fill, made, form, deploy } = copy[id];
  if (id === 'docker-compose') {
    const example = apps.find(({ slug }) => slug === 'etherpad') ?? apps[0];
    return {
      id,
      label,
      intro: `This is how you'd install ${example.name}, for example.`,
      lang: 'shell',
      code: terminal(example),
      notes: [
        "The `.env` starts with a note on the app, and you'll need to fill in anything that's marked as required."
      ]
    };
  }
  const add = `In ${name}, ${paste(platform)}.`;
  if (url) {
    const passwords = form
      ? `${fill}, fill in any passwords that it asks for. The rest are made for you`
      : (made ?? (fill && `${fill}, fill in any passwords that it needs`));
    const steps = [say(pick, { app: 'an app' }), passwords, deploy].filter(Boolean);
    return {
      id,
      label,
      intro: add,
      lang: 'text',
      code: url,
      steps: steps.map((step) => `${step}.`)
    };
  }
  return {
    id,
    label,
    steps: [
      "Pick one of the apps, and copy the file that's on its page.",
      add,
      ...(made ? [`${made}.`] : []),
      `${deploy}.`
    ]
  };
}

/** How to get apps onto a platform, whichever one you're after */
export const platformPanel = (platform: Platform, apps: App[]): Panel => ({
  id: platform.id,
  name: platform.name,
  tabs: [platformTab(platform, apps)]
});

function composeTabs(app: App): Tab[] {
  const needed = needs(asked(app, 'docker-compose'));
  const command = dockerRun(app);
  return [
    {
      id: 'compose',
      label: 'compose.yml',
      intro:
        'Save this as `compose.yml` with the `.env` next to it, then run `docker compose up -d` there.',
      lang: 'yaml',
      code: app.compose
    },
    {
      id: 'env',
      label: '.env',
      intro: needed
        ? `Fill in the ${needed}. The rest can stay as it is.`
        : 'It all works as it is, so only change what you want to.',
      lang: 'env',
      code: app.env
    },
    {
      id: 'terminal',
      label: 'terminal',
      intro: 'This downloads both of the files, then starts it.',
      lang: 'shell',
      code: terminal(app)
    },
    ...(command
      ? [
          {
            id: 'run',
            label: 'docker run',
            intro: needed
              ? `This starts it without either of the files. Put the ${needed} between the quotes first.`
              : 'This starts it with one command, and without either of the files.',
            lang: 'shell' as const,
            code: command
          }
        ]
      : [])
  ];
}

/** TrueNAS has nowhere to fill anything in, so TrueNas.svelte does that to the file first */
function truenasTab(app: App, platform: Platform): Tab {
  const { label, deploy } = copy.truenas;
  const asks = asked(app, 'truenas');
  const made = asks.filter(({ recipe }) => recipe);
  const shown = made.filter(({ secret }) => !secret);
  const intro = sentences(
    made.length > 0 && `The ${needs(made)} ${made.length > 1 ? 'are' : 'is'} already filled in.`,
    asks.length > made.length && 'Type in the address before you copy the file.',
    shown.length > 0 && `Save the ${needs(shown)} somewhere, or type in your own.`
  );
  // It won't take a name that starts with a number
  const called = /^\d/.test(app.slug) ? `app-${app.slug}` : app.slug;
  return {
    id: 'truenas',
    label,
    intro: intro || "There's nothing that you have to fill in.",
    lang: 'yaml',
    code: app.on.truenas.file ?? '',
    steps: [`In TrueNAS, ${paste(platform, `call it \`${called}\``)}.`, `${deploy}.`],
    notes: [
      ...(made.length
        ? [
            "The passwords and keys are new each time you open this page. So to change something later, hit `Edit` on the app in TrueNAS, and don't paste in a new file."
          ]
        : []),
      `We haven't got a TrueNAS to try this on, so please [tell us](${site.reportApp}) if it doesn't work.`
    ]
  };
}

/** The step about an app's settings, for platforms that have somewhere to put them */
function fillingIn(app: App, id: PlatformId) {
  const { fill, made } = copy[id];
  const asks = asked(app, id);
  const makes = app.settings.some(
    (setting) => !setting.url && filledBy(setting, app, id) === 'them'
  );
  if (!asks.length) return made && makes ? `${made}.` : "There's nothing that you have to fill in.";

  const makeable = asks.filter(({ recipe }) => recipe);
  const [recipe, ...others] = new Set(makeable.map(({ recipe }) => recipe?.join(' ')));
  const them = makeable.length > 1 ? 'them' : 'one';
  const which = makeable.length < asks.length ? `the ${needs(makeable)}` : them;
  return sentences(
    `${fill}, fill in the ${needs(asks)}.`,
    others.length > 0 && "There's a command for each password and key in the settings below.",
    recipe && !others.length && `You can make ${which} with \`openssl rand -${recipe}\`.`,
    makes && 'The rest are made for you.'
  );
}

const skippedTab = (app: App, { id, name }: Platform, why: string): Tab => ({
  id,
  label: `Not on ${name}`,
  intro: `${app.name} won't work on ${name}, as ${why}.`,
  notes: ['Pick another platform, or run it with Docker Compose.']
});

const mainList = `main [Portainer Templates](${site.mainList}) list`;
const aboutMainList: Record<Listing, string[]> = {
  ours: [`It's in the ${mainList} as well, so if that's the one you use then skip the URL.`],
  theirs: [
    `The ${mainList} has a different version of this, so you'll need our URL to get this one.`
  ],
  none: []
};

/** How to get one app onto a platform, or why you can't */
export function appPanel(app: App, platform: Platform, listing: Listing = 'none'): Panel {
  const { id, name, url } = platform;
  const { skip } = app.on[id];
  if (skip) return { id, name, tabs: [skippedTab(app, platform, skip)] };
  if (id === 'docker-compose') return { id, name, tabs: composeTabs(app) };
  if (id === 'truenas') return { id, name, tabs: [truenasTab(app, platform)] };

  const { label, pick = '', deploy } = copy[id];
  const path = app.web.path.replace(/\/$/, '');
  const host = addressOn(app, id);
  const address = host ? `\`${host}${path}\`` : `${path && `\`${path}\` on `}its domain`;
  const steps = [
    url ? `${say(pick, { app: app.name })}.` : `In ${name}, ${paste(platform)}.`,
    fillingIn(app, id),
    `${deploy}${app.web.port ? `, and open ${address}` : ''}.`
  ];
  return {
    id,
    name,
    tabs: [
      {
        id,
        label,
        intro: url
          ? `If you haven't added our list yet, ${paste(platform)}.`
          : 'Copy this file first.',
        lang: url ? 'text' : 'yaml',
        code: url ?? app.on[id].file ?? '',
        steps,
        notes: id === 'portainer' ? aboutMainList[listing] : []
      }
    ]
  };
}
