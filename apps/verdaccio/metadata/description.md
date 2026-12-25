Private npm registry and caching proxy: publish your own packages to it, and install everything else through it so npmjs downloads get cached locally. Works with npm, yarn and pnpm.

Open `http://<your-host>:4873` to browse packages, and point npm at it with `npm config set registry http://<your-host>:4873/`. Anything it doesn't host comes from npmjs and gets cached.

There's no admin: `npm login --registry http://<your-host>:4873/` makes an account the first time, and any account can publish and unpublish any package. Sign-ups stay open and packages can be read without logging in, which is upstream's default and only changes in its config.yaml, so keep it on your own network.

Authors with an email get their avatar from Gravatar in the web UI. Accounts, packages, the npmjs cache and the generated token secret live in the `verdaccio-storage` folder.

Docs: https://www.verdaccio.org/docs/docker
