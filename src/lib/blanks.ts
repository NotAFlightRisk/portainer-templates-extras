import type { Setting } from '#lib/types.js';

const blank = /\$\$|\$\{(\w+):[?-][^}]*\}/g;

/** Safe inside YAML's double quotes, and from compose, which takes a $ for a variable */
const quoted = (value: string) =>
  value.replace(/[\\"$]/g, (char) => (char === '$' ? '$$' : `\\${char}`));

/** The file with each blank filled in, as long as there's something to put in it */
export const fill = (file: string, values: Record<string, string>, as = (text: string) => text) =>
  file.replace(blank, (match, name) => (values[name] ? as(quoted(values[name])) : match));

/** What openssl rand would give you */
export function make([kind, size]: NonNullable<Setting['recipe']>) {
  const bytes = crypto.getRandomValues(new Uint8Array(Number(size)));
  if (kind === 'base64') return btoa(String.fromCharCode(...bytes));
  return Array.from(bytes, (byte) => byte.toString(16).padStart(2, '0')).join('');
}

/** An address the way the app wants it, however it was typed */
export function address(typed: string, setting: Pick<Setting, 'url' | 'default'>) {
  const text = typed.trim().replace(/\/+$/, '');
  if (!text || setting.url === 'host') return text;
  const full = /^https?:\/\//i.test(text) ? text : `http://${text}`;
  const origin = full.replace(/^\w+:\/\/[^/]+/, (start) => start.toLowerCase());
  return origin + (setting.default.endsWith('/') ? '/' : '');
}
