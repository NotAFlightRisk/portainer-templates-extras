import type { Lang } from '#lib/types.js';

const entities: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;'
};

export const escape = (text: string) => text.replace(/[&<>"']/g, (char) => entities[char]);

const span = (kind: string) => (match: string) => `<span class="${kind}">${match}</span>`;

const rules: Record<Lang, [RegExp, string][]> = {
  yaml: [
    [/^\s*-?\s*[\w.-]+(?=:(\s|$))/, 'key'],
    [/\$\{[^}]*\}/g, 'var']
  ],
  env: [[/^\w+(?==)/, 'key']],
  shell: [
    [/^[\w-]+/, 'key'],
    [/(?<=\s)--?[\w-]+/g, 'flag'],
    [/\$\{[^}]*\}/g, 'var']
  ],
  text: []
};

/** Escaped HTML with a few spans for colour. Comments are whole lines, so they skip the rest */
export function highlight(code: string, lang: Lang) {
  return code
    .split('\n')
    .map((line) => {
      const safe = escape(line);
      if (lang === 'text') return safe.replaceAll('/', '/<wbr>');
      if (/^\s*#/.test(line)) return span('comment')(safe);
      return rules[lang].reduce((html, [pattern, kind]) => html.replace(pattern, span(kind)), safe);
    })
    .join('\n');
}

/** Stops a flag or an arrow getting split after its hyphen at the end of a line */
export const unsplit = (html: string) =>
  html.replace(/(\s|<code>)(-[^\s<]+)/g, '$1<span class="unsplit">$2</span>');

/** Escapes text, then does `code` and [links](https://...), for the lines around a code block */
export const inline = (text: string) =>
  unsplit(
    escape(text)
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\[([^\]]+)\]\((https:[^)]+)\)/g, '<a href="$2">$1</a>')
  );
