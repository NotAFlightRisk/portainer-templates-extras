export const site = {
  name: 'Selfhosted Templates',
  url: 'https://selfhosted-templates.peng.ly',
  repo: 'https://github.com/NotAFlightRisk/selfhosted-templates',
  requestApp:
    'https://github.com/NotAFlightRisk/selfhosted-templates/issues/new?template=request_app.yml',
  addApp:
    'https://github.com/NotAFlightRisk/selfhosted-templates/blob/main/.github/CONTRIBUTING.md',
  reportApp:
    'https://github.com/NotAFlightRisk/selfhosted-templates/issues/new?template=broken_template.yml',
  mainList: 'https://portainer-templates.as93.net',
  author: 'https://github.com/NotAFlightRisk'
};

const logo = (slug: string) => `https://portfolio.peng.ly/logos/${slug}.svg`;

export const moreApps = [
  {
    name: 'Patchcall',
    url: 'https://patchcall.peng.ly',
    logo: logo('patchcall'),
    about: "Security alerts for your self-hosted apps, only when there's a fix"
  },
  {
    name: 'statusquo',
    url: 'https://statusquo.peng.ly',
    logo: logo('statusquo'),
    about: 'All the status pages you rely on, on one board'
  },
  {
    name: 'peng-top',
    url: 'https://github.com/NotAFlightRisk/peng-top',
    logo: logo('peng-top'),
    about: 'A system monitor in your browser, like htop with proper graphs'
  },
  {
    name: 'Token Usage Dashboard',
    url: 'https://github.com/NotAFlightRisk/token-usage-dashboard',
    logo: logo('token-usage-dashboard'),
    about: 'See where your Claude Code, Codex and OpenCode tokens go'
  }
];
