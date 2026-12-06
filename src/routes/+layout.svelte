<script lang="ts">
  import inter from '@fontsource-variable/inter/files/inter-latin-wght-normal.woff2?url';
  import '@fontsource-variable/geist-mono';
  import '../app.css';
  import { onMount } from 'svelte';
  import Footer from '#lib/components/Footer.svelte';
  import Header from '#lib/components/Header.svelte';
  import { loadPlausible } from '#lib/plausible.js';

  let { children } = $props();

  onMount(() => loadPlausible());
</script>

<svelte:head>
  <link rel="preload" href={inter} as="font" type="font/woff2" crossorigin="anonymous" />
</svelte:head>

<a class="skip pill primary" href="#content">Skip to content</a>
<Header />
<main id="content">
  {@render children()}
</main>
<Footer />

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
