<script lang="ts">
  let { text }: { text: string } = $props();
</script>

<h1>
  {text} <span class="who">for <span class="nowrap">self-hosted</span> apps</span>
</h1>

<style>
  h1 {
    font-size: var(--text-hero);
    font-weight: 800;
    line-height: 1.02;
    letter-spacing: -0.03em;
  }

  .who {
    display: block;
    color: var(--accent);
  }

  .nowrap {
    white-space: nowrap;
  }
</style>
