<script lang="ts">
  import { onMount } from 'svelte';
  import { address, fill, make } from '#lib/blanks.js';
  import { escape, highlight } from '#lib/highlight.js';
  import Install from './Install.svelte';
  import type { Panel, Setting } from '#lib/types.js';

  interface Props {
    panel: Panel;
    asks: Setting[];
    port: string | null;
  }
  let { panel, asks, port }: Props = $props();

  let typed: Record<string, string> = $state({});
  onMount(() => {
    for (const { name, recipe } of asks) if (recipe) typed[name] = make(recipe);
  });

  const values = $derived(
    Object.fromEntries(
      asks.map((setting) => {
        const text = typed[setting.name] ?? '';
        return [setting.name, setting.url ? address(text, setting) : text];
      })
    )
  );
  const tabs = $derived(
    panel.tabs.map((tab) => {
      const file = tab.code ?? '';
      const html = fill(highlight(file, 'yaml'), values, escape);
      return { ...tab, code: fill(file, values), html };
    })
  );

  const kinds = {
    full: {
      pattern: String.raw`\s*([Hh]ttps?:\/\/)?(\[[\da-fA-F:]+\]|[^\s\/:]+)(:\d+)?(\/\S*)?\s*`,
      example: () => `http://192.168.1.20:${port}`
    },
    host: { pattern: String.raw`\s*[^\s\/:]+\s*`, example: () => '192.168.1.20' }
  };
</script>

<form onsubmit={(event) => event.preventDefault()}>
  <Install {...panel} {tabs}>
    {#snippet fields()}
      {#if asks.length}
        <noscript>
          <p>
            That takes JavaScript. Without it, you'll have to fill in anything with a :? yourself.
          </p>
        </noscript>
      {/if}
      {#each asks.filter(({ secret }) => !secret) as { name, label, help, url } (name)}
        <div class="field">
          <label for={name}>{label}</label>
          <input
            id={name}
            bind:value={typed[name]}
            required
            pattern={url && kinds[url].pattern}
            placeholder={url && kinds[url].example()}
            title={url && `Something like ${kinds[url].example()}`}
            inputmode={url && 'url'}
            autocomplete="off"
            autocapitalize="off"
            spellcheck="false"
            aria-describedby={help && `${name}-help`}
          />
          {#if help}<p id="{name}-help">{help}</p>{/if}
        </div>
      {/each}
    {/snippet}
  </Install>
</form>

<style>
  .field {
    display: grid;
    gap: var(--space-2xs);
  }

  label {
    color: var(--text);
    font-weight: 600;
  }

  input {
    min-width: 0;
    padding: var(--space-xs) var(--space-s);
    border: 1px solid var(--line);
    border-radius: var(--radius-s);
    background: var(--canvas);
    color: var(--text);
    font: 500 0.8125rem / 1.6 var(--font-mono);

    &::placeholder {
      color: var(--text-faint);
    }

    &:focus-visible {
      border-color: var(--accent);
      outline-offset: 0;
    }

    &:user-invalid {
      border-color: var(--warn);
    }
  }

  p {
    font-size: var(--text-xs);
  }
</style>
