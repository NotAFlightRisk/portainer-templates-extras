import { ids, type PlatformId } from '#lib/platforms.js';

export const chosen: { id: PlatformId } = $state({ id: ids[0] });

/** Hides whatever's marked data-on for the other platforms, see +layout.svelte */
export function choose(id: PlatformId) {
  chosen.id = id;
  document.documentElement.dataset.platform = id;
  try {
    localStorage.platform = id;
  } catch {
    // Some browsers can be set to say no, so then it lasts until you leave
  }
}
