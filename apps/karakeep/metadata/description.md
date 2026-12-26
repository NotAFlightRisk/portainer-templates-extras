Bookmark manager for links, notes, images and PDFs. Keeps a readable copy and a screenshot of each page, searches all of the text inside them, and can tag everything for you with AI. Has browser extensions, and apps for iPhone and Android.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:3950` straight away and click Sign up, as the first account is the admin. After that, anyone who can open it can still sign up. To stop that, add `KARAKEEP_CLOSE_SIGNUPS` set to `true` to its settings. You can add people yourself under Admin settings --> Users.

If you give it an OpenAI key, then whatever you save gets sent to OpenAI to be tagged. To use Ollama instead, leave the key blank and add `OLLAMA_BASE_URL` the same way, like `http://192.168.1.20:11434`, with the names of your models in `INFERENCE_TEXT_MODEL` and `INFERENCE_IMAGE_MODEL`. For anything else that works like OpenAI, it's `OPENAI_BASE_URL` and a key.

It won't save pages from your own network unless their names or addresses are in `KARAKEEP_LAN_HOSTS`, like `nas.local,192.168.1.20`.

It comes with its own Chrome for reading pages and taking screenshots of them, so it needs about 1 GB of memory. Everything you save is in the `karakeep-data` folder, and `karakeep-search` is only the search index. It works fine over plain http, and the admin page checks GitHub for new versions.

Docs: https://docs.karakeep.app/installation/docker
