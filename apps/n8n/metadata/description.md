Workflow automation, a lot like Zapier. You join up steps on a canvas to move things between your apps, run them on a schedule or when something happens, and drop in code or AI where you need it.

Open `http://<your-host>:5678` and make your account, which will be the owner. There are no sign-ups after that, you invite people under Settings.

Webhook links say `localhost` until you fill in the address, so do that if other apps need to reach your workflows. It's also what services like Google send you back to when you connect them, and most of those want a proper domain with HTTPS. If you've got that, add `N8N_SECURE_COOKIE` to its settings, set to `true`, and `N8N_PROXY_HOPS`, set to `1`.

Your workflows and saved logins are all in the `n8n-data` folder, along with the key that unlocks them, so back that up. Code steps can use JavaScript or Python, and run in a container of their own. Always update the two containers together, as they need to be on the same version.

It's free to use for yourself or inside your own company, but you can't sell it on as a service.

Docs: https://docs.n8n.io/hosting
