<script lang="ts">
  import AppLogo from './AppLogo.svelte';
  import type { Card } from '#lib/types.js';

  let { apps }: { apps: Pick<Card, 'slug' | 'name' | 'logo'>[] } = $props();

  const shown = 14;
</script>

<div class="frame strip-frame">
  <div class="strip">
    <p>In the list</p>
    <ul>
      {#each apps.slice(0, shown) as { slug, name, logo } (slug)}
        <li>
          <a href="/{slug}" title={name}>
            <AppLogo src={logo} title={name} size={28} eager />
            <span class="visually-hidden">{name}</span>
          </a>
        </li>
      {/each}
      {#if apps.length > shown}
        <li><a class="more" href="/#apps">+{apps.length - shown} more</a></li>
      {/if}
    </ul>
  </div>
</div>

<style>
  .strip-frame {
    padding-bottom: var(--space-2xl);
  }

  .strip {
    display: grid;
    grid-template-columns: auto 1fr;
    border: 1px solid var(--line-soft);
    border-radius: var(--radius-l);
    background: var(--surface);

    & > p {
      display: flex;
      align-items: center;
      padding: var(--space-m) var(--space-l);
      border-right: 1px solid var(--line-soft);
      color: var(--text-faint);
      font-size: var(--text-s);
    }

    & ul {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-s);
      margin: 0;
      padding: var(--space-m) var(--space-l);
      list-style: none;
    }

    & a {
      display: block;
      border-radius: var(--radius-m);
      filter: grayscale(1) brightness(1.3);
      opacity: 0.8;
      transition:
        filter 0.3s var(--ease-out),
        opacity 0.3s var(--ease-out);

      &:hover,
      &:focus-visible {
        filter: none;
        opacity: 1;
      }
    }

    & .more {
      padding-inline: var(--space-xs);
      color: var(--text-muted);
      filter: none;
      font-size: var(--text-s);
      text-decoration: none;
    }

    @media (max-width: 40rem) {
      grid-template-columns: 1fr;

      & > p {
        border-right: 0;
        border-bottom: 1px solid var(--line-soft);
      }
    }
  }
</style>
