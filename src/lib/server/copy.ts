import type { PlatformId } from '#lib/platforms.js';
import { site } from '#lib/site.js';

interface Copy {
  heading: string;
  lead: string;
  know: string[];
  /** How apps get in and who makes the passwords, for the table of platforms */
  adding: string;
  secrets: string;
  /** What it calls the thing that you paste in */
  label: string;
  paste?: string;
  pick?: string;
  /** Where you fill things in, or what to say if it makes them up itself */
  fill?: string;
  made?: string;
  /** Whether whatever it doesn't make is left on a form for you */
  form?: boolean;
  deploy?: string;
  /** Whether it puts apps on a domain, and not on a port of your server */
  domain?: boolean;
  /** Where an app's settings are */
  settings?: string;
}

/** {where}, {app}, {named} and {total} get filled in, see say() */
export const copy: Record<PlatformId, Copy> = {
  portainer: {
    heading: 'Portainer templates',
    lead: 'Portainer gets its app templates from a URL. Give it ours, and you can deploy any of these {total} apps from a short form.',
    adding: 'Paste in one URL',
    secrets: 'You fill them in',
    label: 'URL',
    paste: 'go to `{where}`, paste this in as the URL and save',
    pick: 'Open App Templates and pick {app}',
    fill: 'On the form',
    deploy: 'Hit `Deploy the stack`',
    settings: "They're on the form when you deploy it.",
    know: [
      "It only takes one URL, so ours replaces the list that you've got now. Anything you've already installed stays as it is.",
      `The main [Portainer Templates](${site.mainList}) list has hundreds more apps, and it pulls these in too, unless it already has its own version. If you're already using that one, you don't need ours.`,
      "Portainer can't make up passwords, but there's a command next to each one that does."
    ]
  },
  dockhand: {
    heading: 'Dockhand templates',
    lead: "Add us as a source, and these {total} apps turn up in Dockhand next to the ones that you've already got.",
    adding: 'Paste in one URL',
    secrets: 'You fill them in',
    label: 'Source URL',
    paste: 'go to `{where}`, give it a name and paste this in as the URL',
    pick: 'Find {app} under Browse and click on it',
    fill: 'In the environment variables',
    deploy: 'Hit `Create & Start`',
    settings: "They're in the stack's environment variables.",
    know: [
      "You can have as many sources as you like, so this won't replace anything.",
      "Dockhand can't make up passwords, but there's a command for each one on the app's page here."
    ]
  },
  arcane: {
    heading: 'Arcane templates',
    lead: 'Arcane gets its templates from registries. Add ours, and these {total} apps are there with the rest.',
    adding: 'Paste in one URL',
    secrets: 'You fill them in',
    label: 'Registry URL',
    paste: 'go to `{where}`, and paste this in as the Registry URL',
    pick: 'Find {app} under Templates and hit `Create Project`',
    fill: 'In the `Environment (.env)` box',
    deploy: 'Hit `Create Project`, then `Up`',
    settings: "They're in the `.env`, which says what each one is for.",
    know: [
      "You can have more than one registry, so this won't replace anything.",
      "Arcane can't make up passwords, but there's a command for each one in the `.env`."
    ]
  },
  dokploy: {
    heading: 'Dokploy templates',
    lead: 'Give Dokploy our URL, and you can pick from these {total} apps. It makes up the passwords and keys, and gives each app a domain.',
    adding: 'Paste in one URL',
    secrets: 'Made for you',
    label: 'Template source',
    paste: "open a project, go to `{where}` (it's the gear) and paste this in",
    pick: 'Search for {app}, pick it and hit `Create`',
    fill: 'In its Environment tab',
    made: "The passwords, keys and domain are done for you, and they're in its Environment tab",
    deploy: 'Hit `Deploy`',
    domain: true,
    settings: "They're in its Environment tab.",
    know: [
      "It only uses one source at a time, so you won't see Dokploy's own templates until you hit `Reset` in the same place.",
      "The app's web page is only on its domain, and not on a port of your server."
    ]
  },
  coolify: {
    heading: 'Coolify templates',
    lead: "Coolify can't load a list of apps, so you paste them in one at a time. It still makes up the passwords and keys, and gives each app a domain.",
    adding: 'Paste in a file for each app',
    secrets: 'Made for you',
    label: 'Docker Compose file',
    paste: 'go to `{where}`, paste the file in and hit `Create service`',
    fill: 'Under Environment Variables',
    made: "The passwords and keys are made for you, and they're under Environment Variables",
    deploy: 'Hit `Deploy`',
    domain: true,
    settings: "They're under Environment Variables.",
    know: [
      "Use the file from the Coolify steps here, and not an app's normal Compose file. Coolify would take a hint like `Set a password` as the actual password.",
      "The app's web page is only on its domain, and not on a port of your server."
    ]
  },
  caprover: {
    heading: 'CapRover templates',
    lead: 'Give CapRover our URL, and these {total} apps turn up on its One-Click App page. It fills in the passwords and keys for you, and gives each app a domain.',
    adding: 'Paste in one URL',
    secrets: 'Made for you',
    label: 'Repository URL',
    paste:
      'go to `{where}`, paste this in at the bottom of the page and hit `Connect New Repository`',
    pick: 'Search for {app} on that page, pick it and give it a name',
    fill: 'On the form',
    made: "The passwords and keys are already on the form, so save any that you'll log in with",
    deploy: 'Hit `Deploy`',
    domain: true,
    settings:
      "They're on the form when you deploy it, and under `App Configs` on its page after that.",
    know: [
      "You can have as many repositories as you like, so this won't replace anything.",
      'If an app has a database, CapRover makes that an app of its own, like `etherpad-postgres` for `etherpad`. So to remove one, delete them both.',
      'It starts out on plain HTTP. Hit `Enable HTTPS` on its page once your domain works.',
      'Some of the apps need CapRover 1.17 or newer. It tells you to update if yours is too old.'
    ]
  },
  truenas: {
    heading: 'TrueNAS templates',
    lead: "TrueNAS can run any Compose file as a custom app, but it's got no form for the settings. So each app here has a file with them already filled in, ready to paste.",
    adding: 'Paste in a file for each app',
    secrets: 'Made in your browser',
    label: 'Custom Config',
    paste:
      "go to `{where}` (it's under the three dots), {named} and paste the file in as the Custom Config",
    deploy: "Hit `Save`, and once it's running there's a `Web UI` button to open it",
    know: [
      "You'll need TrueNAS 24.10 or newer, as the ones before that ran apps on Kubernetes.",
      "The passwords and keys never leave your browser. They're new each time you open the page, so stick with the ones that you pasted in.",
      'To change something later, hit `Edit` on the app and change it in there.',
      `We haven't got a TrueNAS to try these on, so please [tell us](${site.reportApp}) if one doesn't work.`
    ]
  },
  runtipi: {
    heading: 'Runtipi app store',
    lead: 'Add our app store to Runtipi, and these {total} apps are there with the rest. It makes up most of the passwords and keys for you.',
    adding: 'Paste in one URL',
    secrets: 'Mostly made for you',
    label: 'Appstore URL',
    paste: 'go to `{where}`, call it `Selfhosted` and paste this in as the URL',
    pick: 'Find {app} in the App Store and hit `Install`',
    fill: 'On the form',
    made: 'The passwords and keys are made for you',
    form: true,
    deploy: 'Hit `Install` at the bottom',
    settings:
      "They're on the form when you install it, and under `Settings` on its page after that.",
    know: [
      "You can have as many app stores as you like, so this won't replace anything.",
      "To get the newest version of an app, hit `Restart` on its page. Runtipi only tells you about an update when we've changed how the app runs."
    ]
  },
  umbrel: {
    heading: 'Umbrel app store',
    lead: 'Add our app store to Umbrel, and you can install any of these {total} apps without filling anything in. It makes up all of the passwords and keys for you.',
    adding: 'Paste in one URL',
    secrets: 'Made for you',
    label: 'App store URL',
    paste: 'go to `{where}`, paste this in as the URL and hit `Add`',
    pick: 'Hit `Open` next to our store, and find {app}',
    made: 'The passwords and keys are made for you. If you need one to log in, Umbrel shows you it when you open the app',
    deploy: 'Hit `Install`',
    settings:
      'Right-click the app on your home screen and open `Settings`, then look for Environment variables under `Advanced`.',
    know: [
      "You can have as many app stores as you like, so this won't replace anything.",
      'Umbrel asks for your Umbrel password before it opens an app. To let other people or other apps in, open the settings of that app and turn off `Require Umbrel login`.',
      'Each app is on its usual port with a 2 in front, so `9001` is `29001`. Umbrel has hundreds of apps of its own, and they already use a lot of the usual ones.',
      "We've only tried these on umbrelOS 2."
    ]
  },
  zimaos: {
    heading: 'ZimaOS app store',
    lead: 'Add our app store to ZimaOS, and you can install any of these {total} apps without filling anything in.',
    adding: 'Paste in one URL',
    secrets: 'None of its apps need any',
    label: 'App store URL',
    paste: 'go to `{where}`, paste this in as the URL and hit `Add`',
    pick: 'Find {app} in the App Store',
    deploy: 'Hit `Install`',
    settings: "Hit the three dots on its icon and open `Manage`, and they're under Environment.",
    know: [
      "You can have as many app stores as you like, so this won't replace anything.",
      'To update an app, go to `App Store --> My Apps --> Update`. We get the newest version of everything each Tuesday.',
      "An app's data is in `/DATA/AppData`, in a folder that's named after it, like `selfhosted-wallos`.",
      "We've only tried these on ZimaOS 1.8."
    ]
  },
  casaos: {
    heading: 'CasaOS app store',
    lead: 'Add our app store to CasaOS, and you can install any of these {total} apps without filling anything in.',
    adding: 'Paste in one URL',
    secrets: 'None of its apps need any',
    label: 'App store URL',
    paste: 'go to `{where}`, paste this in as the URL and hit `Add`',
    pick: 'Find {app} in the App Store',
    deploy: 'Hit `Install`, then `Next Steps`',
    settings:
      "Hit the three dots on its icon and open `Settings`, and they're under Environment Variables.",
    know: [
      "You can have as many app stores as you like, so this won't replace anything.",
      'To update an app, hit the three dots on its icon and then `Check then update`. We get the newest version of everything each Tuesday.',
      "An app's data is in `/DATA/AppData`, in a folder that's named after it, like `selfhosted-wallos`."
    ]
  },
  'docker-compose': {
    heading: 'Docker Compose files',
    lead: "Each of these {total} apps is a normal Compose file, so you don't need a platform at all. The settings are in a `.env` next to it, which says what they're for.",
    adding: 'Download two files for each app',
    secrets: 'You fill them in',
    label: 'terminal',
    settings: 'They go in the `.env`, which says what each one is for.',
    know: [
      'Apps that only need the one container have a `docker run` command as well.',
      'To update an app, run `docker compose pull` and then `docker compose up -d`.'
    ]
  }
};

export const say = (text: string, values: Record<string, string | number>) =>
  text.replace(/\{(\w+)\}/g, (match, key) => String(values[key] ?? match));
