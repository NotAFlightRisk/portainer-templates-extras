Metasearch engine that sends your searches to lots of others and puts the results on one page, without any tracking or ads. Covers the web, images, videos, news, maps, code and more, and AI apps can use it to search the web.

Open `http://<your-host>:8460` and search. There's no login, so anyone who can reach it can use it, and the search engines might start blocking your server if a lot of people do.

The contact address is sent to Wikipedia, Wikidata and OpenStreetMap, as they want to know who's asking. Leave it blank and you just won't get results from those three.

Whatever you change under Preferences is kept in a cookie, so it's only for the browser you're in. To change it for everyone, edit `settings.yml` in the `searxng-config` folder and restart it.

That's also how you let AI apps like Open WebUI search with it. They need the results as JSON, which is off at first, so add `search: {formats: [html, json]}` on a line of its own at the end of that file.

It asks DuckDuckGo for suggestions while you're typing, and you can turn that off under Preferences. Everything works over plain http.

Docs: https://docs.searxng.org
