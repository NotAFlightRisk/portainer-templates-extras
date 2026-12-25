<script lang="ts">
  import type { Snippet } from 'svelte';

  let { title, children }: { title: string; children: Snippet } = $props();

  const id = $props.id();
</script>

<aside aria-labelledby={id}>
  <h2 {id}>{title}</h2>
  {@render children()}
</aside>

<style>
  aside {
    position: sticky;
    top: var(--space-l);
    display: grid;
    gap: var(--space-l);
    align-self: start;
    padding: var(--space-l);
    border: 1px solid var(--line-soft);
    border-radius: var(--radius-l);
    background: var(--surface);

    @media (max-width: 60rem) {
      position: static;
    }
  }

  h2 {
    font-size: var(--text-l);
    font-weight: 600;

    &::after {
      content: '';
      display: block;
      width: 2.5rem;
      height: 1px;
      margin-top: var(--space-s);
      background: var(--accent);
    }
  }
</style>
