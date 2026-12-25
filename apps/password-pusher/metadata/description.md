Share passwords, text, files and links as a link that expires after a set number of views or days, so they don't sit in someone's chat history or inbox forever.

Open `http://<your-host>:5150`, which goes straight to a first-run page for the admin account. It wants a boot code from the container's logs: search them for _Boot Code_. After that, anyone who can reach it can push without an account, and sign up for one too. To stop either, add `PWPUSH_ANONYMOUS` = `false` or `PWPUSH_DISABLE_SIGNUPS` = `true` to its settings and redeploy. Pushes, files and accounts live in the `pwpush-storage` folder. Text is encrypted with the master key there, but uploaded files are kept as they are.

Docs: https://docs.pwpush.com
