File syncing that goes straight between your devices, with no cloud in the middle. Everything's encrypted on the way, it can keep old versions of files that get changed or deleted, and there are apps for Windows, macOS, Linux and Android.

Open `http://<your-host>:8384` and log in with your username (it's `admin` if you left that blank) and password. They're only read on the first start, so change them under Actions --> Settings --> GUI after that.

You'll need Syncthing on your other devices too. Add this one there with its ID, from Actions --> Show ID, then say yes when it asks about them here. They won't find it on your own network by themselves, so open its Advanced tab on each of them and put `tcp://<your-server>:22000` in the addresses box (or whichever sync port you picked). Without that it still works, but usually through a public relay, which is a lot slower.

When you add a folder, start its path with `~/`, like `~/Photos`. That's the `syncthing-data` folder, which has your files, settings and this device's ID in it, and Syncthing can't save anywhere else.

It uses Syncthing's own servers to find your devices, and sends crash reports to its developers. You can turn those off with `crashReportingEnabled` under Actions --> Advanced --> Options. It asks before it sends any usage stats.

Docs: https://docs.syncthing.net
