<script lang="ts">
  import AppCard from '#lib/components/AppCard.svelte';
  import AppLogo from '#lib/components/AppLogo.svelte';
  import Crumbs from '#lib/components/Crumbs.svelte';
  import Icon from '#lib/components/Icon.svelte';
  import Install from '#lib/components/Install.svelte';
  import Picker from '#lib/components/Picker.svelte';
  import Seo from '#lib/components/Seo.svelte';
  import SideCard from '#lib/components/SideCard.svelte';
  import TrueNas from '#lib/components/TrueNas.svelte';
  import { inline, unsplit } from '#lib/highlight.js';
  import { site } from '#lib/site.js';

  let { data } = $props();

  const app = $derived(data.app);
  const { services, images, volumes } = $derived(data.stack);
  const withSettings = $derived(data.whereSettings.map(({ on }) => on).join(' '));
  const onPorts = $derived(
    data.opens.filter(
      ({ value: { address, fixed } }) => !fixed && (address || services[0].ports.length > 1)
    )
  );
  const files = $derived(`${site.repo}/tree/main/apps/${app.slug}`);
  const report = $derived(`${site.reportApp}&title=${encodeURIComponent(`[Broken]: ${app.name}`)}`);

  const hostPort = (mapping: string) => mapping.split(':').at(-2) ?? mapping;
  const clip = (text: string, max = 155) => {
    if (text.length <= max) return text;
    const cut = text.lastIndexOf(' ', max - 3);
    return `${text.slice(0, cut > 0 ? cut : max - 3)}...`;
  };

  const graph = $derived([
    {
      '@type': 'SoftwareApplication',
      name: app.name,
      description: app.description,
      url: `${site.url}/${app.slug}`,
      image: app.logo,
      sameAs: app.source,
      applicationCategory: app.categories.join(', '),
      operatingSystem: 'Linux (Docker)',
      offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' }
    },
    {
      '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Apps', item: site.url },
        { '@type': 'ListItem', position: 2, name: app.name, item: `${site.url}/${app.slug}` }
      ]
    }
  ]);
</script>

<Seo
  title="{app.name}: Portainer template and Docker Compose file"
  description={clip(
    `Install ${app.name} with Portainer, Coolify, Dokploy, TrueNAS or Docker Compose. ${app.description}`
  )}
  {graph}
/>

<!-- Some platforms put the web page on a domain or another port, and keep its own one shut -->
{#snippet onServer(mapping: string)}
  {#if app.web.port && hostPort(mapping) === app.web.port}
    {#each data.opens as { on, value: { address } } (on)}
      <span data-on={on}>
        {#if address}<code>{address.split(':').at(-1)}</code>{:else}<em>Its domain</em>{/if}
      </span>
    {/each}
  {:else}
    <code>{hostPort(mapping)}</code>
  {/if}
{/snippet}

<div class="band head">
  <div class="frame hero">
    <div class="intro">
      <Crumbs from="Apps" href="/#apps" to={app.name} />
      <header>
        <AppLogo src={app.logo} title={app.name} size={56} eager />
        <div class="title">
          <h1>
            {#each app.name.split(/\b(?=[A-Z])/) as word}{word}<wbr />{/each}
          </h1>
          <p class="categories">{app.categories.join(' / ')}</p>
        </div>
      </header>
      <p class="lead">{app.description}</p>
      <div class="actions">
        <a class="pill ghost" href={app.source}><Icon name="github" /> Source code</a>
        {#if app.docs}<a class="pill ghost" href={app.docs}>Docs</a>{/if}
      </div>
    </div>

    <section id="install" class="install" aria-labelledby="install-title">
      <h2 id="install-title">Install {app.name}</h2>
      <Picker legend="Pick your platform" />
      {#key app.slug}
        {#each data.panels as panel (panel.id)}
          <div data-on={panel.id}>
            {#if panel.id === 'truenas'}
              <TrueNas {panel} asks={data.truenasAsks} port={app.web.port} />
            {:else}
              <Install {...panel} />
            {/if}
          </div>
        {/each}
      {/key}
    </section>

    <section class="notes" data-on={data.works}>
      <h2>Good to know</h2>
      {#each data.guides as { on, value } (on)}
        <div class="note" data-on={on}>
          {#each value as paragraph (paragraph)}
            <p>{@html unsplit(paragraph)}</p>
          {/each}
        </div>
      {/each}
    </section>
  </div>
</div>

<div class="band">
  <div class="frame with-aside">
    <div class="main">
      {#if data.settings.length}
        <section data-on={withSettings}>
          <h2>Settings</h2>
          {#each data.whereSettings as { on, value } (on)}
            <p data-on={on}>{@html inline(value)}</p>
          {/each}
          <div class="table">
            <table>
              <thead>
                <tr>
                  <th scope="col">Variable</th>
                  <th scope="col">What it's for</th>
                  <th scope="col">Default</th>
                </tr>
              </thead>
              <tbody>
                {#each data.settings as { label, help, options, how_to_make, on, names, starts } (names[0].value)}
                  <tr data-on={on}>
                    <td>
                      {#each names as { on, value } (on)}
                        <code data-on={on}>{value}</code>
                      {/each}
                    </td>
                    <td data-label="What it's for">
                      <strong>{label}</strong>
                      {help}
                      {#if options.length}One of {options.join(', ')}.{/if}
                      {#each starts.filter(({ value }) => value.by === 'you') as { on } (on)}
                        <span data-on={on}>{how_to_make}</span>
                      {/each}
                    </td>
                    <td data-label="Default">
                      {#each starts as { on, value: { by, value } } (on)}
                        <span data-on={on}>
                          {#if by}
                            <em>{by === 'you' ? 'Needs filling in' : 'Made for you'}</em>
                          {:else if value}
                            <code>{value}</code>
                          {:else}
                            <em>Blank is fine</em>
                          {/if}
                        </span>
                      {/each}
                    </td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </section>
      {/if}

      {#if services.length > 1}
        <section>
          <h2>Services</h2>
          <p>These are the containers that it runs, and the ports that they open.</p>
          <div class="table">
            <table>
              <thead>
                <tr>
                  <th scope="col">Service</th>
                  <th scope="col">Image</th>
                  <th scope="col">Ports</th>
                </tr>
              </thead>
              <tbody>
                {#each services as service (service.name)}
                  <tr>
                    <td><code>{service.name}</code></td>
                    <td data-label="Image"><code>{service.image}</code></td>
                    <td data-label="Ports">
                      {#each service.ports as mapping (mapping)}
                        {@render onServer(mapping)}
                      {:else}
                        <em>Internal only</em>
                      {/each}
                    </td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </section>
      {:else}
        <section>
          <h2>Ports and storage</h2>
          <p>
            The volumes are where the data lives, so keep them when you update.
            {#each onPorts as { on } (on)}
              <span data-on={on}>
                If something else is using a port on your server already, change that one.
              </span>
            {/each}
          </p>
          <div class="table">
            <table>
              <thead>
                <tr><th scope="col">On your server</th><th scope="col">In the container</th></tr>
              </thead>
              <tbody>
                {#each services[0].ports as mapping (mapping)}
                  <tr>
                    <td>{@render onServer(mapping)}</td>
                    <td data-label="In the container"><code>{mapping.split(':').at(-1)}</code></td>
                  </tr>
                {/each}
                {#each services[0].volumes as volume (volume)}
                  <tr>
                    <td><code>{volume.split(':')[0]}</code></td>
                    <td data-label="In the container"><code>{volume.split(':')[1]}</code></td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </section>
      {/if}
    </div>

    <SideCard title="At a glance">
      <dl>
        <div>
          <dt>{images.length > 1 ? 'Images' : 'Image'}</dt>
          {#each images as image (image)}
            <dd><code>{image}</code></dd>
          {/each}
        </div>
        {#if app.web.port}
          <div data-on={data.works}>
            <dt>Opens on</dt>
            {#each data.opens as { on, value: { address } } (on)}
              <dd data-on={on}>
                {#if address}
                  <code>{address}{app.web.path.replace(/\/$/, '')}</code>
                {:else}
                  Its own domain
                {/if}
              </dd>
            {/each}
          </div>
        {/if}
        {#if volumes.length}
          <div>
            <dt>Data</dt>
            <dd>{volumes.length} {volumes.length === 1 ? 'volume' : 'volumes'}</dd>
          </div>
        {/if}
        {#if data.listed !== undefined}
          <div data-on="portainer">
            <dt>In the main list</dt>
            <dd>{{ ours: 'Yes', theirs: 'Its own version', none: 'Not yet' }[data.listed]}</dd>
          </div>
        {/if}
      </dl>
      <ul class="links">
        <li><a class="arrow-link" href={app.source}>Source code <Icon name="arrow" /></a></li>
        <li><a class="arrow-link" href={files}>Template on GitHub <Icon name="arrow" /></a></li>
        <li><a class="arrow-link" href={report}>Report a problem <Icon name="arrow" /></a></li>
      </ul>
    </SideCard>
  </div>
</div>

<section class="band">
  <div class="frame section">
    <div class="section-head">
      <h2>More apps</h2>
    </div>
    <ul class="related">
      {#each data.related as other (other.slug)}
        <li><AppCard app={other} /></li>
      {/each}
    </ul>
  </div>
</section>

<style>
  .head {
    border-top: 0;
  }

  .hero {
    display: grid;
    grid-template:
      'intro install' auto
      'notes install' 1fr / minmax(0, 0.9fr) minmax(0, 1.1fr);
    gap: var(--space-xl) var(--space-2xl);
    align-items: start;
    padding-block: var(--space-xl) var(--space-2xl);

    @media (max-width: 60rem) {
      grid-template: 'intro' 'install' 'notes' / minmax(0, 1fr);
    }
  }

  .intro {
    grid-area: intro;
    display: grid;
    gap: var(--space-l);
  }

  .install {
    grid-area: install;
    display: grid;
    gap: var(--space-s);
    padding-top: var(--space-xl);

    & h2 {
      font-size: var(--text-2xl);
      font-weight: 700;
    }

    @media (max-width: 60rem) {
      padding-top: 0;
    }
  }

  header {
    display: flex;
    align-items: center;
    gap: var(--space-l);
  }

  .title {
    flex: 1;
    display: grid;
    gap: var(--space-xs);
    container-type: inline-size;
  }

  h1 {
    font-size: min(var(--text-hero), 12cqi);
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.03em;
    overflow-wrap: anywhere;
  }

  .categories {
    color: var(--text-faint);
    font-size: var(--text-s);
  }

  .lead {
    max-width: 44rem;
    color: var(--text-muted);
    font-size: var(--text-l);
    line-height: 1.75;
  }

  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-s);
  }

  .main {
    display: grid;
    gap: var(--space-2xl);
    min-width: 0;

    & section {
      display: grid;
      gap: var(--space-m);
      align-content: start;
    }

    & h2 {
      font-size: var(--text-2xl);
      font-weight: 700;
    }

    & section > p {
      max-width: 44rem;
      color: var(--text-muted);
    }
  }

  .notes {
    grid-area: notes;
    display: grid;
    gap: var(--space-s);

    & h2 {
      font-size: var(--text-xl);
      font-weight: 600;
    }
  }

  .note {
    display: grid;
    gap: var(--space-s);
    padding: var(--space-l);
    border: 1px solid var(--line-soft);
    border-radius: var(--radius-m);
    background: var(--surface);
    color: var(--text-muted);
    font-size: var(--text-s);
    line-height: 1.75;
    overflow-wrap: anywhere;

    & :global(b) {
      color: var(--text);
    }
  }

  dl {
    display: grid;
    gap: var(--space-m);
    margin: 0;
  }

  dt {
    color: var(--text-faint);
    font-size: var(--text-xs);
  }

  dd {
    margin: 0;
    font-size: var(--text-s);
    overflow-wrap: anywhere;
  }

  .links {
    display: grid;
    gap: var(--space-xs);
    margin: 0;
    padding: var(--space-m) 0 0;
    border-top: 1px solid var(--line-soft);
    list-style: none;
  }

  .related {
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
</style>
