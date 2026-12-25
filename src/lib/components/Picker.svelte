<script lang="ts">
  import { page } from '$app/state';
  import { choose, chosen } from '#lib/platform.svelte.js';

  let { legend }: { legend: string } = $props();
</script>

<fieldset>
  <legend>{legend}</legend>
  {#each page.data.platforms as { id, name } (id)}
    <label>
      <input
        type="radio"
        name="platform"
        value={id}
        autocomplete="off"
        checked={chosen.id === id}
        onchange={() => choose(id)}
      />
      <span class="picked" data-on={id}></span>
      <span>{name}</span>
    </label>
  {/each}
</fieldset>

<style>
  fieldset {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-xs);
    min-width: 0;
    margin: 0;
    padding: 0;
    border: 0;
  }

  legend {
    margin-bottom: var(--space-xs);
    padding: 0;
    color: var(--text-muted);
    font-size: var(--text-s);
  }

  label {
    position: relative;
    display: inline-flex;
    align-items: center;
    min-height: 2.25rem;
    padding-inline: var(--space-m);
    border: 1px solid var(--line);
    border-radius: var(--radius-pill);
    font-size: var(--text-s);
    font-weight: 600;
    cursor: pointer;
    transition: background-color 0.2s var(--ease-out);

    &:hover {
      background: var(--surface-raised);
    }

    &:has(:focus-visible) {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    & > span {
      position: relative;
    }
  }

  input {
    position: absolute;
    inset: 0;
    margin: 0;
    opacity: 0;
    cursor: pointer;
  }

  label > .picked {
    position: absolute;
    inset: -1px;
    border: 1px solid var(--accent);
    border-radius: inherit;
    background: var(--accent-soft);
  }
</style>
