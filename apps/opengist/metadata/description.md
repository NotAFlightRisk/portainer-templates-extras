Pastebin built on Git, like GitHub Gist: every snippet is a repo you can clone, push to and fork, with syntax highlighting, Markdown, embeds, search, and public, unlisted or private gists.

Open `http://<your-host>:6157` and register. The first account becomes the admin and sign-ups stay open after it, so once everyone's in, tick Disable signup under Admin --> Configuration (invitations still work). Public gists can be read without logging in unless you tick Require login there too.

Every gist is a Git repo: clone and push over http, or over SSH once you've added a key under Settings. Anyone who adds an email gets their avatar from Gravatar, which the same admin page can turn off. Behind an HTTPS proxy, add `OPENGIST_URL` (like `https://gist.example.com`) to its settings and update the stack, so the login cookie is Secure and passkeys work.

The SQLite database, every gist's repo, the search index and the generated secret key live in the `opengist-opengist` folder.

Docs: https://opengist.io/docs
