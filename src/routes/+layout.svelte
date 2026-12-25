<script lang="ts">
  import inter from '@fontsource-variable/inter/files/inter-latin-wght-normal.woff2?url';
  import '@fontsource-variable/geist-mono';
  import '../app.css';
  import { onMount } from 'svelte';
  import Footer from '#lib/components/Footer.svelte';
  import Header from '#lib/components/Header.svelte';
  import { choose } from '#lib/platform.svelte.js';
  import { ids, isPlatform } from '#lib/platforms.js';
  import { loadPlausible } from '#lib/plausible.js';

  let { data, children } = $props();

  const others = ids
    .map((id) => `[data-platform='${id}'] [data-on]:not([data-on~='${id}'])`)
    .join(',');
  const onlyChosen = `<style>${others}{display:none!important}</style>`;

  onMount(() => {
    const saved = document.documentElement.dataset.platform ?? '';
    choose(isPlatform(saved) ? saved : ids[0]);
    loadPlausible();
  });
</script>

<svelte:head>
  <link rel="preload" href={inter} as="font" type="font/woff2" crossorigin="anonymous" />
  {@html onlyChosen}
</svelte:head>

<a class="skip pill primary" href="#content">Skip to content</a>
<Header />
<main id="content">
  {@render children()}
</main>
<Footer platforms={data.platforms} />

<style>
  .skip {
    position: absolute;
    top: var(--space-s);
    left: var(--space-s);
    z-index: 10;
    translate: 0 -200%;

    &:focus {
      translate: 0;
    }
  }
</style>
