import { defineParams } from '@sveltejs/kit/params';
// The build loads this with plain Node, which won't find a .ts file by its .js name
import { isPlatform } from './lib/platforms.ts';

export const params = defineParams({
  platform: (param) => (isPlatform(param) ? param : undefined)
});
