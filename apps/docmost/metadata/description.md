Wiki and documentation tool that looks a lot like Notion, where people can edit the same page together. Has spaces, groups and permissions, comments, page history, search, attachments, and draw.io, Excalidraw and Mermaid diagrams.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:8560` straight away and make your workspace, as the first person there becomes its owner. It can take a few minutes to start if your disk is slow. Nobody can sign up after that, so add people under Settings --> Members. If you haven't set up email, use Copy link next to their invite and send it to them yourself. That link starts with the address you filled in.

To send invites and password resets by email, add `MAIL_DRIVER` set to `smtp` to its settings, along with `MAIL_FROM_ADDRESS`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME` and `SMTP_PASSWORD`. If it's port 465, you'll need `SMTP_SECURE` set to `true` as well.

Some things need a paid licence, like templates, and they're greyed out without one. The draw.io editor loads from embed.diagrams.net.

Once a day it sends its developers how many users, spaces and pages you've got. Add `DOCMOST_TELEMETRY_OFF` set to `true` the same way to stop that. Pages are in the `docmost-db` folder, and attachments are in `docmost-storage`. It works fine over plain http.

Docs: https://docmost.com/docs/
