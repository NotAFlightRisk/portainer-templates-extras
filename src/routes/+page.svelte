<script lang="ts">
  import AppCard from '#lib/components/AppCard.svelte';
  import AppLogo from '#lib/components/AppLogo.svelte';
  import Headline from '#lib/components/Headline.svelte';
  import Icon from '#lib/components/Icon.svelte';
  import Install from '#lib/components/Install.svelte';
  import LogoStrip from '#lib/components/LogoStrip.svelte';
  import Picker from '#lib/components/Picker.svelte';
  import Seo from '#lib/components/Seo.svelte';
  import { chosen } from '#lib/platform.svelte.js';
  import { moreApps, site } from '#lib/site.js';
  import type { Card } from '#lib/types.js';
  import type { Snapshot } from './$types';

  let { data } = $props();

  const total = $derived(data.apps.length);

  let query = $state('');
  let category = $state('');
  let works = $state(true);

  export const snapshot: Snapshot<{ query: string; category: string; works: boolean }> = {
    capture: () => ({ query, category, works }),
    restore: (saved) => ({ query, category, works } = saved)
  };

  const platform = $derived(data.table.find(({ id }) => id === chosen.id) ?? data.table[0]);

  const categories = $derived([...new Set(data.apps.flatMap((app) => app.categories))].sort());
  const words = $derived(query.toLowerCase().split(/\s+/).filter(Boolean));
  const matches = ({ name, tagline, description, categories }: Card) => {
    const text = [name, tagline, description, ...categories].join(' ').toLowerCase();
    return words.every((word) => text.includes(word));
  };
  const found = $derived(
    data.apps.filter((app) => (!category || app.categories.includes(category)) && matches(app))
  );
  const shown = $derived(found.filter(({ missing }) => !works || !missing.includes(platform.id)));

  const graph = $derived([
    {
      '@type': 'WebSite',
      name: site.name,
      url: site.url,
      description: `One-click templates for self-hosted apps, on ${data.names}.`
    },
    {
      '@type': 'ItemList',
      name: 'Templates for self-hosted apps',
      numberOfItems: total,
      itemListElement: data.apps.map((app, i) => ({
        '@type': 'ListItem',
        position: i + 1,
        url: `${site.url}/${app.slug}`,
        name: app.name
      }))
    }
  ]);
</script>

<Seo
  title="{site.name} - one-click apps for Portainer and more"
  description="Templates for {total} self-hosted apps, ready to install on {data.names}."
  {graph}
/>

<section class="hero">
  <div class="frame layout">
    <div class="pitch">
      <Headline text="One-click templates" />
      <p class="lead">
        {total} apps, ready for {data.panels.length - 1} platforms or plain Docker Compose. They all get
        started up every week to check that they still work, and the most you'll have to fill in is a
        password, a key or an address.
      </p>
      <div class="actions">
        <a class="pill primary" href="#apps">Browse the apps <Icon name="down" /></a>
        <a class="pill ghost" href={site.requestApp}>Request an app</a>
      </div>
    </div>
    <div class="install">
      <Picker legend="Pick your platform" />
      {#each data.panels as panel (panel.id)}
        <div class="panel" data-on={panel.id}>
          <Install {...panel} />
          <a class="arrow-link" href="/{panel.id}">
            More about using it with {panel.name}
            <Icon name="arrow" />
          </a>
        </div>
      {/each}
    </div>
  </div>
</section>

<LogoStrip apps={data.apps} />

<section id="apps" class="band">
  <div class="frame section">
    <div class="section-head">
      <h2>Every app in the list</h2>
      <p>Pick one for its install steps, settings and Compose file.</p>
    </div>

    <form class="filters" role="search" onsubmit={(event) => event.preventDefault()}>
      <label class="search">
        <Icon name="search" />
        <span class="visually-hidden">Search apps</span>
        <input type="search" bind:value={query} placeholder="Search by name or what it does" />
      </label>
      <label class="category">
        <span class="visually-hidden">Category</span>
        <select bind:value={category}>
          <option value="">All categories</option>
          {#each categories as name (name)}
            <option value={name}>{name}</option>
          {/each}
        </select>
      </label>
      {#if platform.total < total}
        <label class="works">
          <input type="checkbox" bind:checked={works} />
          Only what works on {platform.name}
        </label>
      {/if}
    </form>

    <p class="count" aria-live="polite">
      {shown.length === total ? `All ${total} apps` : `${shown.length} of ${total} apps`}
    </p>

    {#if shown.length}
      <ul class="grid">
        {#each shown as app (app.slug)}
          <li><AppCard {app} /></li>
        {/each}
      </ul>
    {:else if found.length}
      <p class="empty">
        {#if found.length > 1}
          None of those work on {platform.name}, but you can untick the box above to see them
          anyway.
        {:else}
          That won't work on {platform.name}, but you can untick the box above to see it anyway.
        {/if}
      </p>
    {:else}
      <p class="empty">
        Nothing matches that. Try another word, or <a href={site.requestApp}>ask for the app</a> and someone
        might add it.
      </p>
    {/if}
  </div>
</section>

<section id="platforms" class="band">
  <div class="frame section">
    <div class="section-head">
      <h2>What you can install them with</h2>
      <p>They each have their own way of adding apps, and not every app works on all of them.</p>
    </div>
    <div class="table">
      <table>
        <thead>
          <tr>
            <th scope="col">Platform</th>
            <th scope="col">Apps</th>
            <th scope="col">Adding them</th>
            <th scope="col">Passwords and keys</th>
          </tr>
        </thead>
        <tbody>
          {#each data.table as { id, name, total, adding, secrets } (id)}
            <tr>
              <td><a href="/{id}">{name}</a></td>
              <td data-label="Apps">{total}</td>
              <td data-label="Adding them">{adding}</td>
              <td data-label="Passwords and keys">{secrets}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  </div>
</section>

<section class="band">
  <div class="frame section paths">
    <article class="path">
      <h2>The main list</h2>
      <p>
        The big one for Portainer. It pulls in templates from all over, including these, so one URL
        gets you hundreds of apps.
      </p>
      <a class="arrow-link" href={site.mainList}>See the main list <Icon name="arrow" /></a>
    </article>
    <article class="path alt">
      <h2>Missing an app?</h2>
      <p>
        Ask for it, or add it yourself. You only have to write a Compose file and a short file about
        the app, and the version for each platform is made from those.
      </p>
      <div class="links">
        <a class="arrow-link" href={site.requestApp}>Request an app <Icon name="arrow" /></a>
        <a class="arrow-link" href={site.addApp}>Contributing guide <Icon name="arrow" /></a>
      </div>
    </article>
  </div>
</section>

<section class="band">
  <div class="frame section">
    <h2 class="more-head">More for self-hosters</h2>
    <ul class="more">
      {#each moreApps as app (app.name)}
        <li>
          <AppLogo src={app.logo} title={app.name} size={28} />
          <div>
            <h3><a href={app.url}>{app.name}</a></h3>
            <p>{app.about}</p>
          </div>
        </li>
      {/each}
    </ul>
  </div>
</section>

<style>
  .layout {
    display: grid;
    grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr);
    gap: var(--space-2xl);
    align-items: center;
    padding-block: var(--space-3xl);

    @media (max-width: 60rem) {
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xl);
      padding-block: var(--space-2xl);
    }
  }

  .pitch {
    display: grid;
    gap: var(--space-l);
  }

  .lead {
    max-width: 34rem;
    color: var(--text-muted);
    font-size: var(--text-l);
    line-height: 1.75;
  }

  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-s);
    padding-top: var(--space-xs);
  }

  .install,
  .panel {
    display: grid;
    gap: var(--space-m);
    min-width: 0;
  }

  .panel .arrow-link {
    justify-self: start;
  }

  .filters {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-s);
  }

  .search {
    display: flex;
    flex: 1 1 18rem;
    align-items: center;
    gap: var(--space-xs);
    padding-inline: var(--space-m);
    border: 1px solid var(--line);
    border-radius: var(--radius-pill);
    background: var(--surface);
    color: var(--text-faint);

    &:focus-within {
      border-color: var(--accent);
    }

    & :global(svg) {
      flex: none;
      width: 1.1rem;
      height: 1.1rem;
    }

    & input {
      flex: 1;
      min-width: 0;
      padding-block: var(--space-s);
      border: 0;
      background: none;
      color: var(--text);
      font: inherit;
      text-overflow: ellipsis;
      outline: none;

      &::placeholder {
        color: var(--text-faint);
      }
    }
  }

  .category {
    @media (max-width: 40rem) {
      flex: 1 0 auto;
    }
  }

  .category select {
    width: 100%;
    height: 100%;
    padding: var(--space-s) var(--space-xl) var(--space-s) var(--space-m);
    border: 1px solid var(--line);
    border-radius: var(--radius-pill);
    background: var(--surface)
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2' stroke-linecap='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E")
      no-repeat right var(--space-m) center / 1rem;
    color: var(--text);
    font: 600 var(--text-s) / 1.4 var(--font-sans);
    appearance: none;
    cursor: pointer;
  }

  .works {
    display: flex;
    align-items: center;
    gap: var(--space-xs);
    min-height: 2.25rem;
    color: var(--text-muted);
    font-size: var(--text-s);
    cursor: pointer;

    & input {
      width: 1.1rem;
      height: 1.1rem;
      margin: 0;
      accent-color: var(--accent);
      cursor: inherit;
    }
  }

  .count {
    margin-top: calc(var(--space-l) * -1);
    color: var(--text-faint);
    font-size: var(--text-s);
    font-variant-numeric: tabular-nums;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr));
    gap: var(--space-m);
    margin: 0;
    padding: 0;
    list-style: none;

    & li {
      display: grid;
    }
  }

  .empty {
    padding: var(--space-2xl) var(--space-l);
    border: 1px dashed var(--line);
    border-radius: var(--radius-l);
    color: var(--text-muted);
    text-align: center;
  }

  .paths {
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 22rem), 1fr));
    gap: var(--space-m);
  }

  .path {
    display: grid;
    align-content: start;
    justify-items: start;
    gap: var(--space-m);
    padding: var(--space-xl);
    border: 1px solid var(--accent);
    border-radius: var(--radius-l);
    background: var(--surface);

    &.alt {
      border-color: var(--accent-alt);

      & .arrow-link {
        color: var(--accent-alt);
      }
    }

    & h2 {
      font-size: var(--text-2xl);
      font-weight: 700;
    }

    & p {
      max-width: 32rem;
      color: var(--text-muted);
    }

    & .links {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-l);
    }
  }

  .more-head {
    font-size: var(--text-xl);
    font-weight: 700;
  }

  .more {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
    gap: var(--space-m);
    margin: 0;
    padding: 0;
    list-style: none;

    & li {
      position: relative;
      display: flex;
      align-items: center;
      gap: var(--space-m);
      padding: var(--space-m);
      border: 1px solid var(--line-soft);
      border-radius: var(--radius-l);
      transition:
        background-color 0.25s var(--ease-out),
        border-color 0.25s var(--ease-out);

      &:hover,
      &:focus-within {
        border-color: var(--line);
        background: var(--surface-raised);
      }
    }

    & h3 {
      font-size: var(--text-m);
      font-weight: 600;
    }

    & a {
      color: var(--text);
      text-decoration: none;

      &::before {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: inherit;
      }
    }

    & p {
      color: var(--text-muted);
      font-size: var(--text-s);
    }
  }
</style>
