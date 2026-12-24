import { envDefault, portainerTab, recommendedUrl, requiredEnv, webPort } from '#lib/install.js';
import { dockerRun, shellSafe } from '#lib/server/docker-run.js';
import { raw } from '#lib/site.js';
import type { App, Env, Stack, Tab } from '#lib/types.js';

/** Quoted only when compose's dotenv parser would otherwise eat a space, # or $ */
const dotenv = (value: string) => {
  if (!value || shellSafe.test(value)) return value;
  if (!value.includes("'")) return `'${value}'`;
  return `"${value.replace(/[\\"$]/g, '\\$&')}"`;
};

export const envFile = (envs: Env[]) =>
  envs
    .map((env) => {
      const about = [env.label, env.description].filter(Boolean).join(' - ');
      return `# ${about}\n${env.name}=${dotenv(envDefault(env))}`;
    })
    .join('\n\n');

export function installTabs(app: App, stack: Stack): Tab[] {
  const { template, title, slug } = app;
  const envs = template.env ?? [];
  const needed = requiredEnv(app, stack)
    .map((env) => env.label.replace(/ \(required\)$|, required(?=\)$)/i, ''))
    .join(' and ');
  const open = webPort(stack);
  const command = dockerRun(app, stack);

  return [
    portainerTab(recommendedUrl(app), [
      `Open App Templates and pick ${title}.`,
      needed
        ? `Fill in ${needed}. Everything else can stay as it is.`
        : 'The form works as it comes, so change only what you want to.',
      `Hit Deploy${open ? `, then open \`http://<your-server>:${open}\` in a browser` : ''}.`
    ]),
    {
      id: 'compose',
      label: 'compose.yml',
      lang: 'yaml',
      code: stack.compose,
      intro: envs.length
        ? 'Save this as `compose.yml` with the `.env` next to it, then run `docker compose up -d` there.'
        : 'Save this as `compose.yml`, then run `docker compose up -d` next to it.'
    },
    ...(envs.length
      ? [
          {
            id: 'env',
            label: '.env',
            lang: 'env' as const,
            code: envFile(envs),
            intro: needed
              ? `Fill in the blanks, as ${title} won't start without them.`
              : 'All optional, the defaults are fine.'
          }
        ]
      : []),
    command
      ? {
          id: 'run',
          label: 'docker run',
          lang: 'shell',
          code: command,
          intro: needed
            ? `Or skip the files. Fill in ${needed} between the quotes, then run it.`
            : 'Or skip the files and start it with one command.'
        }
      : {
          id: 'run',
          label: 'terminal',
          lang: 'shell',
          code: [
            `mkdir ${slug} && cd ${slug}`,
            `curl -fsSL -o compose.yml ${raw}/${template.repository.stackfile}`,
            ...(envs.length ? ['# save the .env tab here as .env first'] : []),
            'docker compose up -d'
          ].join('\n'),
          intro: 'Grab the file and start it.'
        }
  ];
}
