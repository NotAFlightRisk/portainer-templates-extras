Home inventory for keeping tabs on your things, from tools to insurance papers. Give each one a place, photos, receipts, serial numbers and warranty dates, print QR code labels for your boxes, and get a nudge when something needs looking after.

Open `http://<your-host>:7745` and register to make your account. Sign-ups stay open after that, so once everyone's in, add `HOMEBOX_SIGNUPS` to its settings, set to `false`.

Each new account starts with its own empty inventory. To share yours, send them a link from Collection --> Invites, and they can register with that even when sign-ups are closed.

The QR codes on labels point at whichever address you had it open on when you made them, so print them from the one that you'll keep. Scanning them inside the app needs HTTPS, as phones only let a page use the camera then, but your phone's own camera app is fine without it. Everything else works over plain http.

Your things, photos and documents are all in the `homebox-data` folder.

Docs: https://homebox.software/en/
