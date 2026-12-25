<script lang="ts">
  import Crumbs from '#lib/components/Crumbs.svelte';
  import Headline from '#lib/components/Headline.svelte';
  import Icon from '#lib/components/Icon.svelte';
  import Install from '#lib/components/Install.svelte';
  import LogoStrip from '#lib/components/LogoStrip.svelte';
  import Seo from '#lib/components/Seo.svelte';
  import SideCard from '#lib/components/SideCard.svelte';
  import { inline } from '#lib/highlight.js';
  import { choose } from '#lib/platform.svelte.js';
  import { site } from '#lib/site.js';

  let { data } = $props();

  $effect(() => choose(data.id));

  const graph = $derived([
    {
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Platforms', item: `${site.url}/#platforms` },
        { '@type': 'ListItem', position: 2, name: data.name, item: `${site.url}/${data.id}` }
      ]
    }
  ]);
</script>

<Seo
  title="{data.heading} for {data.apps.length} self-hosted apps"
  description={data.lead}
  {graph}
/>

<div class="frame hero">
  <div class="intro">
    <Crumbs from="Platforms" href="/#platforms" to={data.name} />
    <Headline text={data.heading} />
    <p class="lead">{@html inline(data.lead)}</p>
    <div>
      <a class="pill primary" href="/#apps">Browse the apps <Icon name="arrow" /></a>
    </div>
  </div>
  <div class="install">
    {#key data.id}
      <Install {...data.panel} />
    {/key}
  </div>
</div>

<LogoStrip apps={data.apps} />

<div class="band">
  <div class="frame with-aside">
    <section>
      <h2>Good to know</h2>
      <ul class="know">
        {#each data.know as point (point)}
          <li>{@html inline(point)}</li>
        {/each}
      </ul>
    </section>
    <SideCard title="Using something else?">
      <ul class="others">
        {#each data.platforms.filter(({ id }) => id !== data.id) as { id, name } (id)}
          <li><a class="arrow-link" href="/{id}">{name} <Icon name="arrow" /></a></li>
        {/each}
      </ul>
    </SideCard>
  </div>
</div>

<style>
  .hero {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: var(--space-2xl);
    align-items: start;
    padding-block: var(--space-xl) var(--space-2xl);

    @media (max-width: 60rem) {
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xl);
    }
  }

  .intro {
    display: grid;
    gap: var(--space-l);
  }

  h2 {
    font-size: var(--text-2xl);
    font-weight: 700;
  }

  .lead {
    max-width: 38rem;
    color: var(--text-muted);
    font-size: var(--text-l);
    line-height: 1.75;
  }

  .install {
    min-width: 0;
    padding-top: var(--space-xl);

    @media (max-width: 60rem) {
      padding-top: 0;
    }
  }

  .know {
    display: grid;
    gap: var(--space-m);
    max-width: 44rem;
    margin: var(--space-l) 0 0;
    padding-left: var(--space-l);
    color: var(--text-muted);

    & li::marker {
      color: var(--accent);
    }
  }

  .others {
    display: grid;
    gap: var(--space-s);
    margin: 0;
    padding: 0;
    list-style: none;
  }
</style>
