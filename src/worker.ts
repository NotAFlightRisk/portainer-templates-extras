const REPO = 'https://github.com/NotAFlightRisk/selfhosted-templates';
const PACK = 'application/x-git-upload-pack';
const CLONES = ['/runtipi.git/git-upload-pack', '/umbrel.git/git-upload-pack'];

interface Env {
  ASSETS: { fetch: typeof fetch };
}

/** It's all static, apart from a platform cloning its apps, as GitHub has to pack those up */
export default {
  async fetch(request: Request, env: Env) {
    const { pathname } = new URL(request.url);
    if (request.method !== 'POST' || !CLONES.includes(pathname)) return env.ASSETS.fetch(request);

    const headers = new Headers({ 'content-type': `${PACK}-request`, accept: `${PACK}-result` });
    const encoding = request.headers.get('content-encoding');
    if (encoding) headers.set('content-encoding', encoding);
    return fetch(`${REPO}/git-upload-pack`, { method: 'POST', body: request.body, headers });
  }
};
