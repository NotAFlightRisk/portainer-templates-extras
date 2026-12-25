<script lang="ts">
  let { from, href, to }: { from: string; href: string; to: string } = $props();
</script>

<nav aria-label="Breadcrumb">
  <ol>
    <li><a {href}>{from}</a></li>
    <li aria-current="page">{to}</li>
  </ol>
</nav>

<style>
  ol {
    display: flex;
    gap: var(--space-xs);
    margin: 0;
    padding: 0;
    color: var(--text-faint);
    font-size: var(--text-s);
    list-style: none;
  }

  li + li::before {
    content: '/';
    margin-right: var(--space-xs);
  }

  a {
    color: var(--text-muted);
    text-decoration: none;

    &:hover {
      color: var(--text);
    }
  }
</style>
