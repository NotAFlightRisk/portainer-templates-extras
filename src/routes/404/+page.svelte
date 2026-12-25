<script lang="ts">
  import Lost from '#lib/components/Lost.svelte';
</script>

<!-- This becomes 404.html, which Cloudflare shows for anything that isn't here -->
<Lost status={404} />
