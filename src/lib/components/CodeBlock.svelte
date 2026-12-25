<script lang="ts">
  import { highlight } from '#lib/highlight.js';
  import Icon from './Icon.svelte';
  import type { Lang } from '#lib/types.js';

  interface Props {
    code: string;
    lang: Lang;
    label: string;
    /** For when some of it wants colouring in differently */
    html?: string;
  }
  let { code, lang, label, html }: Props = $props();

  // The first line goes under the copy button if there's no room next to it
  const shown = $derived(
    (html ?? highlight(code, lang)).replace(/^.*\n?/, '<span class="first">$&</span>')
  );

  let copied = $state(false);
  let pre: HTMLPreElement;

  async function copy({ currentTarget }: MouseEvent & { currentTarget: HTMLButtonElement }) {
    if (currentTarget.form?.reportValidity() === false) return;
    try {
      await navigator.clipboard.writeText(code);
      copied = true;
      setTimeout(() => (copied = false), 2000);
    } catch {
      getSelection()?.selectAllChildren(pre);
    }
  }
</script>

<div class="code">
  <!-- svelte-ignore a11y_no_noninteractive_tabindex -->
  <pre bind:this={pre} class={{ wrap: lang === 'text' }} tabindex="0"><code>{@html shown}</code
    ></pre>
  <button type="button" onclick={copy}>
    <Icon name={copied ? 'check' : 'copy'} />
    <span>{copied ? 'Copied' : 'Copy'}</span>
    <span class="visually-hidden">{label}</span>
  </button>
  <p class="visually-hidden" aria-live="polite">{copied ? 'Copied to the clipboard' : ''}</p>
</div>

<style>
  .code {
    --copy-width: 5.5rem;

    position: relative;
    border: 1px solid var(--line-soft);
    border-radius: var(--radius-s);
    background: var(--canvas);
  }

  pre {
    margin: 0;
    padding: var(--space-m);
    max-height: 26rem;
    overflow: auto;
    color: rgb(255 255 255 / 0.9);
    font-size: 0.8125rem;
    line-height: 1.85em;
    tab-size: 2;
    scrollbar-width: thin;

    &.wrap {
      white-space: pre-wrap;
      line-height: 1.6;
    }

    & code::before {
      content: '';
      float: right;
      width: calc(var(--copy-width) + var(--space-s));
      height: 1lh;
    }

    & :global(.key) {
      color: var(--accent);
    }

    & :global(.var) {
      color: var(--accent-alt);
    }

    & :global(.flag) {
      color: var(--syntax-flag);
    }

    & :global(.comment) {
      color: var(--text-faint);
    }

    &:not(.wrap) :global(.first) {
      display: flow-root;
      width: max-content;
      max-width: 100%;
      white-space: pre-wrap;
    }
  }

  button {
    position: absolute;
    top: var(--space-s);
    right: var(--space-s);
    display: inline-flex;
    min-width: var(--copy-width);
    align-items: center;
    justify-content: center;
    gap: var(--space-2xs);
    padding: var(--space-2xs) var(--space-s);
    border: 0;
    border-radius: var(--radius-pill);
    background: var(--accent);
    color: var(--accent-ink);
    font: 600 var(--text-xs) / 1.5 var(--font-sans);
    cursor: pointer;
    transition: background-color 0.2s var(--ease-out);

    &:hover {
      background: var(--accent-hover);
    }

    & :global(svg) {
      width: 0.85rem;
      height: 0.85rem;
    }
  }
</style>
