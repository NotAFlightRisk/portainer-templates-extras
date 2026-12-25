/** The ones that have a page here, in the order they're listed */
export const ids = [
  'portainer',
  'dockhand',
  'arcane',
  'dokploy',
  'coolify',
  'caprover',
  'truenas',
  'runtipi',
  'umbrel',
  'zimaos',
  'casaos',
  'docker-compose'
] as const;

export type PlatformId = (typeof ids)[number];

export const isPlatform = (id: string): id is PlatformId => ids.some((known) => known === id);
