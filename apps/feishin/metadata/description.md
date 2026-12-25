Music player for a Navidrome, Jellyfin or OpenSubsonic server, with a modern library browser, a full-screen player, lyrics, scrobbling and a smart playlist editor for Navidrome, all in the browser.

Open `http://<your-host>:9190`, pick Navidrome, Jellyfin or OpenSubsonic, type your music server's address the way your browser reaches it (like `http://192.168.1.10:4533`), then sign in with your account on that server.

Feishin is only the player, so there's nothing to back up here: your servers and settings are saved in the browser, and the music streams straight from your server to it. Open Feishin over https and the server has to be https as well, or the browser blocks it.

To set the server for everyone, so they only type a username and password, add `FEISHIN_SERVER_TYPE` (navidrome, jellyfin or subsonic), `FEISHIN_SERVER_URL` and `FEISHIN_SERVER_LOCK` = `true` to its settings and update the stack. The page checks GitHub for new Feishin releases.

Docs: https://github.com/jeffvli/feishin#web-and-docker
