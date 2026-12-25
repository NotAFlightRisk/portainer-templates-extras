Self-hosted alternative to Pinterest for saving images you like. Pin them from a link, an upload or a browser extension, then sort them with tags and boards that can be public or private.

Open `http://<your-host>:8330` and sign up. The first account isn't an admin, as everyone who signs up is just a normal user.

Anyone who can open the page can sign up, and unless you changed it here, they can see your pins without logging in (apart from the ones you mark as private). Once you've made your account, you can stop any more sign-ups by adding `PINRY_SIGNUPS` to its settings, set to `False`, and redeploying. The button's still there after that, but it won't do anything. Even if your pins are only for people who are logged in, the image files open for anyone who has the link.

Pinry can't fetch images from other machines on your own network, so upload those instead. Your browser gets the icons from jsDelivr, and the avatars from Gravatar (using a hash of your email).

Everything lives in the `pinry-data` folder.

Docs: https://pinry.github.io/pinry/install-with-docker/
