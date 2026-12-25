Collaborative whiteboard where everyone on a board draws at once and sees each other's strokes live, with a pencil, lines, shapes, text and a big canvas to zoom around, saved as SVG.

Open `http://<your-host>:5001` and pick the public board, a private one with a random name, or type in a name of your own (it then lives at `/boards/<name>`).

There are no accounts, so anyone who can reach it can open any board whose name they know and draw on it. Keep it on your own network, or behind a proxy that asks for a login.

Boards are saved as SVG files a couple of seconds after the last change, next to a small moderation database, all in the `wbo-server-data` folder. The download button on the toolbar saves a board as an SVG. For signed links that limit who can open which board, see the JWT part of the docs.

Docs: https://github.com/lovasoa/whitebophir#readme
