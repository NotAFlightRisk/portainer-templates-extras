<script lang="ts">
  import type { Snippet } from 'svelte';
  import { inline } from '#lib/highlight.js';
  import CodeBlock from './CodeBlock.svelte';
  import type { Panel } from '#lib/types.js';

  let { id, name, tabs, fields }: Panel & { fields?: Snippet } = $props();

  let active = $state(0);
  let buttons: HTMLButtonElement[] = $state([]);

  const moves: Record<string, (i: number) => number> = {
    ArrowRight: (i) => (i + 1) % tabs.length,
    ArrowLeft: (i) => (i - 1 + tabs.length) % tabs.length,
    Home: () => 0,
    End: () => tabs.length - 1
  };

  function onkeydown(event: KeyboardEvent) {
    const move = moves[event.key];
    if (!move) return;
    event.preventDefault();
    active = move(active);
    buttons[active].focus();
  }
</script>

<div class="panel">
  <div class="strip">
    {#if tabs.length > 1}
      <div class="tabs" role="tablist" aria-label="Ways to use {name}" tabindex="-1" {onkeydown}>
        {#each tabs as tab, i (tab.id)}
          <button
            bind:this={buttons[i]}
            role="tab"
            id="{id}-{tab.id}-tab"
            aria-selected={i === active}
            aria-controls="{id}-{tab.id}"
            tabindex={i === active ? 0 : -1}
            onclick={() => (active = i)}
          >
            {tab.label}
          </button>
        {/each}
      </div>
    {:else}
      <p class="label">{tabs[0].label}</p>
    {/if}
    <span class="name" aria-hidden="true">{name}</span>
  </div>

  {#each tabs as tab, i (tab.id)}
    <div
      class="body"
      id="{id}-{tab.id}"
      hidden={i !== active}
      role={tabs.length > 1 ? 'tabpanel' : undefined}
      aria-labelledby={tabs.length > 1 ? `${id}-${tab.id}-tab` : undefined}
    >
      {#if tab.intro}
        <p>{@html inline(tab.intro)}</p>
      {/if}
      {@render fields?.()}
      {#if tab.code && tab.lang}
        <CodeBlock code={tab.code} lang={tab.lang} label={tab.label} html={tab.html} />
      {/if}
      {#if tab.steps}
        <ol>
          {#each tab.steps as step (step)}
            <li>{@html inline(step)}</li>
          {/each}
        </ol>
      {/if}
      {#each tab.notes ?? [] as note (note)}
        <p>{@html inline(note)}</p>
      {/each}
    </div>
  {/each}
</div>

<style>
  .panel {
    min-width: 0;
    border: 1px solid var(--line);
    border-radius: var(--radius-m);
    background: var(--surface);
  }

  .strip {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-m);
    padding-right: var(--space-m);
    border-bottom: 1px solid var(--line);
  }

  .tabs {
    display: flex;
    flex-wrap: wrap;
    min-width: 0;
  }

  .tabs button,
  .label {
    flex: none;
    padding: var(--space-s) var(--space-m);
    border: 0;
    border-bottom: 1px solid transparent;
    margin-bottom: -1px;
    background: none;
    color: var(--text-faint);
    font: 500 0.8125rem / 1.5 var(--font-mono);

    @media (max-width: 30rem) {
      padding-inline: var(--space-s);
      font-size: var(--text-xs);
    }
  }

  .tabs button {
    cursor: pointer;
    transition: color 0.2s var(--ease-out);

    &:hover {
      color: var(--text);
    }

    &:focus-visible {
      outline-offset: -2px;
    }
  }

  .label,
  .tabs button[aria-selected='true'] {
    border-bottom-color: var(--accent);
    color: var(--text);
  }

  .name {
    flex: none;
    color: var(--text-faint);
    font: 500 0.6875rem / 1 var(--font-mono);
    letter-spacing: 0.08em;
    text-transform: uppercase;

    @media (max-width: 30rem) {
      display: none;
    }
  }

  .body {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: var(--space-m);
    padding: var(--space-l);
    color: var(--text-muted);
    font-size: var(--text-s);

    &[hidden] {
      display: none;
    }
  }

  ol {
    display: grid;
    gap: var(--space-xs);
    margin: 0;
    padding-left: var(--space-l);

    & li::marker {
      color: var(--accent);
      font-family: var(--font-mono);
    }
  }
</style>
