import { parse } from 'yaml';
import type { Service, Stack } from '#lib/types.js';

interface Compose {
  services: Record<string, { image?: string; ports?: string[]; volumes?: Volume[] }>;
  volumes?: Record<string, unknown>;
}

type Volume = string | { source?: string; target: string };

/** Swaps compose's ${VAR:-default} for its default, as an empty .env would */
export const withDefaults = (text: string) =>
  text.replace(/\$\{\w+(?::?-([^}]*))?[^}]*\}/g, (_, fallback = '') => fallback);

const short = (volume: Volume) =>
  typeof volume === 'string' ? volume : [volume.source, volume.target].filter(Boolean).join(':');

export function readStack(compose: string): Stack {
  const { services, volumes } = parse(compose, { merge: true }) as Compose;
  const list = Object.entries(services).map(
    ([name, { image, ports = [], volumes = [] }]): Service => ({
      name,
      image: image && withDefaults(image),
      ports: ports.map((port) => withDefaults(String(port))),
      volumes: volumes.map(short)
    })
  );
  return {
    services: list,
    images: [...new Set(list.flatMap(({ image }) => image ?? []))],
    volumes: Object.keys(volumes ?? {})
  };
}
