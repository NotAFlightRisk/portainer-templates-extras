Minimalist file sharing: upload any file and get a direct link to it, with no re-encoding, no size limit and an optional expiry date. Guest links let other people upload files to you.

Open `http://<your-host>:4001`, click Log In and enter the password. To change it, edit it in its settings and redeploy. If it's behind a proxy then switch HTTPS on first, as PicoShare sends everyone there.

Share links are built from the address you're on, and anyone with a link can download the file without logging in. Uploads expire after 30 days unless you pick otherwise, and you can change that default under System --> Settings. Guest Links make an upload page for someone else, with optional limits on size and number of files.

Everything, files included, lives in a SQLite database in the `picoshare-data` folder.

Docs: https://codefloe.com/mtlynch/picoshare
