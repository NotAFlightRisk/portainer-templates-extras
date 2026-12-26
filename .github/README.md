<h1 align="center">Selfhosted Templates</h1>
<p align="center">
<i>Ready-to-run self-hosted apps that aren't in the usual lists (yet)</i>
<br />
<b>🌐 <a href="https://selfhosted-templates.peng.ly">selfhosted-templates.peng.ly</a></b><br />
</p>

## Usage

Find your platform, paste in the URL, and the apps show up in its list. If you need the full steps, click on its name.

<!-- platforms -->
| Platform | Apps | Where to go | What to paste |
| --- | --- | --- | --- |
| [Portainer](https://selfhosted-templates.peng.ly/portainer) | 142 | Settings --> App Templates | `https://selfhosted-templates.peng.ly/templates.json` |
| [Dockhand](https://selfhosted-templates.peng.ly/dockhand) | 142 | Templates --> Sources --> Add source | `https://selfhosted-templates.peng.ly/templates.json` |
| [Arcane](https://selfhosted-templates.peng.ly/arcane) | 142 | Templates --> Registries --> Add Registry | `https://selfhosted-templates.peng.ly/arcane.json` |
| [Dokploy](https://selfhosted-templates.peng.ly/dokploy) | 142 | Create --> Template --> Template source | `https://selfhosted-templates.peng.ly/dokploy` |
| [CapRover](https://selfhosted-templates.peng.ly/caprover) | 136 | Apps --> Create App --> One-Click App | `https://selfhosted-templates.peng.ly/caprover` |
| [Runtipi](https://selfhosted-templates.peng.ly/runtipi) | 141 | Settings --> App Stores --> Add appstore | `https://selfhosted-templates.peng.ly/runtipi.git` |
| [Umbrel](https://selfhosted-templates.peng.ly/umbrel) | 141 | App Store --> three dots --> Community App Stores | `https://selfhosted-templates.peng.ly/umbrel.git` |
| [ZimaOS](https://selfhosted-templates.peng.ly/zimaos) | 58 | App Store --> gear by Community store --> + | `https://selfhosted-templates.peng.ly/zimaos/store.json` |
| [CasaOS](https://selfhosted-templates.peng.ly/casaos) | 58 | App Store --> number of apps (top right) --> More apps | `https://selfhosted-templates.peng.ly/casaos.zip` |
<!-- /platforms -->

Portainer and Dokploy only take one URL, so ours replaces the list you've got now, but it won't touch anything you've already installed. The main [Portainer Templates](https://portainer-templates.as93.net) list pulls in every app here too, so if you're using that, you've already got them. Ours is for when you only want these, or want the newest ones before the main list picks them up.

ZimaOS and CasaOS can't ask you for a password or make one up, so they only have the apps that work without one.

### Coolify

Coolify can't load apps from a list, so for that one you paste them in. Go to `New resource --> Docker Compose`, and give it what's in `https://selfhosted-templates.peng.ly/coolify/<app>.yml` (so [this](https://selfhosted-templates.peng.ly/coolify/etherpad.yml) for Etherpad). It'll make up the passwords and pick a domain, and the top of the file says what's left to do.

Don't paste in the normal Compose files, as Coolify would take hints like `Set a password` for the actual password.

### TrueNAS

TrueNAS can't load a list either, and it doesn't have a form for an app's settings. So open the app's page on the [website](https://selfhosted-templates.peng.ly), pick TrueNAS, and it'll fill in the file for you. It makes the passwords in your browser, and they never leave it. Then go to `Discover Apps --> Custom App --> Install via YAML`, and paste the file in.

We haven't got a TrueNAS to try these on, so please [let us know](https://github.com/NotAFlightRisk/selfhosted-templates/issues/new/choose) if one doesn't work.

### Just Docker

Every app is a normal Compose file, so you don't need a platform at all. Here's Etherpad:

```bash
mkdir etherpad && cd etherpad
curl -O https://selfhosted-templates.peng.ly/etherpad/compose.yml
curl -o .env https://selfhosted-templates.peng.ly/etherpad/example.env
nano .env && docker compose up -d
```

The `.env` starts with how to get going, then says what each setting is for. Fill in the ones marked as required, and the rest can stay as they are. There's a page for every app on the [website](https://selfhosted-templates.peng.ly) too, with other ways to install it.

---

## Apps

<!-- apps -->
| App | What it does | Not on |
| --- | --- | --- |
| <img src="https://raw.githubusercontent.com/Bubka/2FAuth/master/public/favicon_lg.png" width="16" alt="" /> [2FAuth](https://github.com/Bubka/2FAuth) | Keep your two-factor codes in one place | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/toeverything/AFFiNE/canary/packages/frontend/core/public/favicon-192.png" width="16" alt="" /> [AFFiNE](https://github.com/toeverything/AFFiNE) | Docs, whiteboards and databases in one workspace |  |
| <img src="https://raw.githubusercontent.com/Mintplex-Labs/anything-llm/master/frontend/public/favicon.png" width="16" alt="" /> [AnythingLLM](https://github.com/Mintplex-Labs/anything-llm) | Chat with your own documents, using any AI model |  |
| <img src="https://raw.githubusercontent.com/apache/answer-website/main/static/img/head-icon.png" width="16" alt="" /> [Apache Answer](https://github.com/apache/answer) | Q&A site for your community or team |  |
| <img src="https://raw.githubusercontent.com/daya0576/beaverhabits/main/statics/images/apple-touch-icon-v4.png" width="16" alt="" /> [Beaver Habit Tracker](https://github.com/daya0576/beaverhabits) | Tick off your habits and see the streaks | CapRover, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/alam00000/bentopdf/main/public/images/favicon-512x512.png" width="16" alt="" /> [BentoPDF](https://github.com/alam00000/bentopdf) | Merge, split, convert and edit PDFs in your browser |  |
| <img src="https://raw.githubusercontent.com/henrygd/beszel/main/internal/site/public/static/icon.png" width="16" alt="" /> [Beszel](https://github.com/henrygd/beszel) | Keep an eye on all your servers from one page |  |
| <img src="https://raw.githubusercontent.com/bytebase/bytebase/main/frontend/src/assets/logo-icon.svg" width="16" alt="" /> [Bytebase](https://github.com/bytebase/bytebase) | Review and roll out database changes as a team | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/72992104?s=256" width="16" alt="" /> [Casdoor](https://github.com/casdoor/casdoor) | One login for all your other apps | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/certimate-go/certimate/main/ui/public/logo.svg" width="16" alt="" /> [Certimate](https://github.com/certimate-go/certimate) | Get, renew and deploy SSL certificates automatically | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/dgtlmoon/changedetection.io/master/changedetectionio/static/favicons/android-chrome-256x256.png" width="16" alt="" /> [changedetection.io](https://github.com/dgtlmoon/changedetection.io) | Get an alert when a web page changes |  |
| <img src="https://avatars.githubusercontent.com/u/177466511?s=256" width="16" alt="" /> [ChartDB](https://github.com/chartdb/chartdb) | Draw your database's diagram from a single query |  |
| <img src="https://raw.githubusercontent.com/cloudreve/frontend/master/public/static/img/logo512.png" width="16" alt="" /> [Cloudreve](https://github.com/cloudreve/cloudreve) | Your own cloud drive, with share links and WebDAV |  |
| <img src="https://raw.githubusercontent.com/Athou/commafeed/master/commafeed-client/src/assets/logo.svg" width="16" alt="" /> [CommaFeed](https://github.com/Athou/commafeed) | RSS reader in the style of Google Reader |  |
| <img src="https://raw.githubusercontent.com/C4illin/ConvertX/main/public/apple-touch-icon.png" width="16" alt="" /> [ConvertX](https://github.com/C4illin/ConvertX) | Convert files between over a thousand formats |  |
| <img src="https://raw.githubusercontent.com/9001/copyparty/hovudstraum/docs/logo-sq.svg" width="16" alt="" /> [copyparty](https://github.com/9001/copyparty) | File server with resumable uploads and WebDAV | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/gchq/CyberChef/master/src/web/static/images/logo/cyberchef_512.png" width="16" alt="" /> [CyberChef](https://github.com/gchq/CyberChef) | Encode, decode and pick apart data in your browser |  |
| <img src="https://raw.githubusercontent.com/databasus/databasus/main/assets/logo-square.svg" width="16" alt="" /> [Databasus](https://github.com/databasus/databasus) | Scheduled database backups, with one-click restores |  |
| <img src="https://raw.githubusercontent.com/dbgate/dbgate/master/app/icons/128x128.png" width="16" alt="" /> [DbGate](https://github.com/dbgate/dbgate) | Browse and edit all your databases in one place | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/docmost/docmost/main/apps/client/public/icons/app-icon-512x512.png" width="16" alt="" /> [Docmost](https://github.com/docmost/docmost) | Wiki that a whole team can write in at once | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/docusealco/docuseal/master/public/apple-icon-180x180.png" width="16" alt="" /> [DocuSeal](https://github.com/docusealco/docuseal) | Get documents filled in and signed online |  |
| <img src="https://raw.githubusercontent.com/Dolibarr/dolibarr/develop/htdocs/theme/dolibarr_256x256_color.png" width="16" alt="" /> [Dolibarr](https://github.com/Dolibarr/dolibarr) | ERP and CRM for small businesses and freelancers | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/donetick/donetick/develop/assets/icon.png" width="16" alt="" /> [Donetick](https://github.com/donetick/donetick) | Chores and tasks, shared out around the house |  |
| <img src="https://raw.githubusercontent.com/AienTech/dossier/main/src/app/icon.svg" width="16" alt="" /> [Dossier](https://github.com/AienTech/dossier) | Track job applications, with a CV and letter for each | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/drawdb-io/drawdb/main/src/assets/icon-dark.png" width="16" alt="" /> [drawDB](https://github.com/drawdb-io/drawdb) | Draw database diagrams and export them as SQL |  |
| <img src="https://raw.githubusercontent.com/alextselegidis/easyappointments/main/logo.png" width="16" alt="" /> [Easy!Appointments](https://github.com/alextselegidis/easyappointments) | Let people book appointments with you online | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/lin-snow/Ech0/main/web/public/android-chrome-512x512.png" width="16" alt="" /> [Ech0](https://github.com/lin-snow/Ech0) | Personal microblog for short posts and photos |  |
| <img src="https://raw.githubusercontent.com/espocrm/espocrm/master/client/img/favicon-196.png" width="16" alt="" /> [EspoCRM](https://github.com/espocrm/espocrm) | Keep track of customers, leads and sales | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/ether/etherpad/develop/src/etherpad_icon.svg" width="16" alt="" /> [Etherpad](https://github.com/ether/etherpad) | Write documents together in real time | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/evcc-io/evcc/master/assets/public/meta/android-chrome-512x512.png" width="16" alt="" /> [evcc](https://github.com/evcc-io/evcc) | Charge your electric car from spare solar |  |
| <img src="https://raw.githubusercontent.com/excalidraw/excalidraw/master/public/favicon.svg" width="16" alt="" /> [Excalidraw](https://github.com/excalidraw/excalidraw) | Whiteboard for sketching diagrams that look hand-drawn |  |
| <img src="https://raw.githubusercontent.com/mayswind/ezbookkeeping/main/public/touchicon.png" width="16" alt="" /> [ezBookkeeping](https://github.com/mayswind/ezbookkeeping) | Log what you spend and earn, on any device | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/jeffvli/feishin/development/assets/icons/256x256.png" width="16" alt="" /> [Feishin](https://github.com/jeffvli/feishin) | Web player for Navidrome, Jellyfin and OpenSubsonic |  |
| <img src="https://raw.githubusercontent.com/firefly-iii/firefly-iii/main/public/images/logo.png" width="16" alt="" /> [Firefly III](https://github.com/firefly-iii/firefly-iii) | See where your money goes, with budgets and reports | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Flagsmith/flagsmith/main/docs/static/img/logo.svg" width="16" alt="" /> [Flagsmith](https://github.com/Flagsmith/flagsmith) | Switch features in your apps on and off | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/dullage/flatnotes/develop/client/assets/apple-touch-icon.png" width="16" alt="" /> [flatnotes](https://github.com/dullage/flatnotes) | Notes app that's just a folder of Markdown files | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/FreshRSS/FreshRSS/edge/p/themes/icons/favicon-256.png" width="16" alt="" /> [FreshRSS](https://github.com/FreshRSS/FreshRSS) | Read all your RSS feeds in one place |  |
| <img src="https://raw.githubusercontent.com/go-gitea/gitea/main/assets/logo.svg" width="16" alt="" /> [Gitea](https://github.com/go-gitea/gitea) | Host your own Git repos, with issues and pull requests |  |
| <img src="https://avatars.githubusercontent.com/u/13361707?s=256" width="16" alt="" /> [GLPI](https://github.com/glpi-project/glpi) | Keep track of IT kit and handle support tickets | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/gotify/server/master/ui/public/static/mstile-310x310.png" width="16" alt="" /> [Gotify](https://github.com/gotify/server) | Send yourself messages from scripts, servers and apps | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/gristlabs/grist-core/main/static/icons/favicon.png" width="16" alt="" /> [Grist](https://github.com/gristlabs/grist-core) | Spreadsheet that works like a database | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/halo-dev/halo/main/ui/src/assets/logo.png" width="16" alt="" /> [Halo](https://github.com/halo-dev/halo) | Website and blog you run from a web console | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/13053880" width="16" alt="" /> [Healthchecks](https://github.com/healthchecks/healthchecks) | Get told when a backup or scheduled job doesn't run | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/sysadminsmedia/homebox/main/frontend/public/pwa-512x512.png" width="16" alt="" /> [Homebox](https://github.com/sysadminsmedia/homebox) | Keep track of everything you own, and where you put it | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Pouzor/homelable/main/docs/logo/icon-512.svg" width="16" alt="" /> [Homelable](https://github.com/Pouzor/homelable) | Live map of everything on your home network | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/JellyStat/Jellystat-UI/main/public/icon-b-512.png" width="16" alt="" /> [Jellystat](https://github.com/JellyStat/Jellystat) | See who watched what on Jellyfin and Emby | CapRover, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/fccview/jotty/main/public/app-icons/android-chrome-512x512.png" width="16" alt="" /> [jotty·page](https://github.com/fccview/jotty) | Checklists and notes, saved as Markdown files |  |
| <img src="https://raw.githubusercontent.com/jupyterlab/jupyterlab/main/packages/ui-components/style/icons/jupyter/jupyter.svg" width="16" alt="" /> [JupyterLab](https://github.com/jupyter/docker-stacks) | Python notebooks for poking at data |  |
| <img src="https://raw.githubusercontent.com/kanboard/kanboard/main/assets/img/adaptive-favicon.svg" width="16" alt="" /> [Kanboard](https://github.com/kanboard/kanboard) | Kanban boards that stay out of the way |  |
| <img src="https://raw.githubusercontent.com/usekaneo/kaneo/main/apps/web/public/favicon.svg" width="16" alt="" /> [Kaneo](https://github.com/usekaneo/kaneo) | Project boards for small teams, with a backlog and Gantt charts | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/karakeep-app/karakeep/main/apps/mobile/assets/icon.png" width="16" alt="" /> [Karakeep](https://github.com/karakeep-app/karakeep) | Save links, notes and pictures, and find them again later | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/rajnandan1/kener/main/static/logo.png" width="16" alt="" /> [Kener](https://github.com/rajnandan1/kener) | Status page that does its own monitoring | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/kimai/kimai/main/public/touch-icon-512x512.png" width="16" alt="" /> [Kimai](https://github.com/kimai/kimai) | Track your time, and turn it into invoices | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/TomBursch/kitchenowl/main/kitchenowl/macos/Runner/Assets.xcassets/AppIcon.appiconset/app_icon_128.png" width="16" alt="" /> [KitchenOwl](https://github.com/TomBursch/kitchenowl) | Shopping lists and recipes for the household | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/langflow-ai/langflow/main/src/frontend/src/assets/LangflowLogoColor.svg" width="16" alt="" /> [Langflow](https://github.com/langflow-ai/langflow) | Build AI agents and workflows by dragging boxes | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/LibreChat-AI/LibreChat/main/client/public/assets/logo.svg" width="16" alt="" /> [LibreChat](https://github.com/LibreChat-AI/LibreChat) | One chat for OpenAI, Claude, Gemini and local models |  |
| <img src="https://avatars.githubusercontent.com/u/77352747?s=256" width="16" alt="" /> [LibreTranslate](https://github.com/LibreTranslate/LibreTranslate) | Translate text and documents on your own server |  |
| <img src="https://raw.githubusercontent.com/Kovah/LinkAce/2.x/public/apple-touch-icon.png" width="16" alt="" /> [LinkAce](https://github.com/Kovah/LinkAce) | Keep, tag and check on your bookmarks | Runtipi, Umbrel, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/sissbruecker/linkding/master/assets/logo.svg" width="16" alt="" /> [linkding](https://github.com/sissbruecker/linkding) | Save, tag and search your bookmarks | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/linkwarden/linkwarden/main/apps/web/public/icon.png" width="16" alt="" /> [Linkwarden](https://github.com/linkwarden/linkwarden) | Save links, with a copy of each page in case it goes away | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/knadh/listmonk/master/static/public/static/favicon.png" width="16" alt="" /> [listmonk](https://github.com/knadh/listmonk) | Newsletters and mailing lists, sent through your own mail server | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/livebook-dev/livebook/main/assets/public/images/logo.png" width="16" alt="" /> [Livebook](https://github.com/livebook-dev/livebook) | Interactive Elixir notebooks, saved as Markdown | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/LearningCircuit/local-deep-research/main/src/local_deep_research/web/static/favicon.png" width="16" alt="" /> [Local Deep Research](https://github.com/LearningCircuit/local-deep-research) | AI that researches a question and cites its sources |  |
| <img src="https://raw.githubusercontent.com/hargata/lubelog/main/wwwroot/defaults/lubelogger_icon_192.png" width="16" alt="" /> [LubeLogger](https://github.com/hargata/lubelog) | Log your car's fuel, services and repairs |  |
| <img src="https://raw.githubusercontent.com/s1t5/mail-archiver/main/wwwroot/icons/icon-512x512.png" width="16" alt="" /> [Mail Archiver](https://github.com/s1t5/mail-archiver) | Searchable archive of all your email accounts | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Maintainerr/Maintainerr/development/apps/ui/public/logo.png" width="16" alt="" /> [Maintainerr](https://github.com/Maintainerr/Maintainerr) | Clear out films and shows nobody watches |  |
| <img src="https://raw.githubusercontent.com/marimo-team/marimo/main/frontend/public/apple-touch-icon.png" width="16" alt="" /> [marimo](https://github.com/marimo-team/marimo) | Python notebooks where every cell stays up to date | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/64070190?s=256" width="16" alt="" /> [Mathesar](https://github.com/mathesar-foundation/mathesar) | Spreadsheet-style interface for Postgres | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/mealie-recipes/mealie/mealie-next/frontend/public/icons/android-chrome-512x512.png" width="16" alt="" /> [Mealie](https://github.com/mealie-recipes/mealie) | Save recipes from any site and plan your meals |  |
| <img src="https://raw.githubusercontent.com/usememos/memos/main/web/public/android-chrome-192x192.png" width="16" alt="" /> [Memos](https://github.com/usememos/memos) | Quick notes in a private timeline |  |
| <img src="https://raw.githubusercontent.com/mermaid-js/mermaid-live-editor/develop/static/favicon.svg" width="16" alt="" /> [Mermaid Live Editor](https://github.com/mermaid-js/mermaid-live-editor) | Write diagrams as text and see them as you type |  |
| <img src="https://raw.githubusercontent.com/miniflux/v2/main/internal/ui/static/bin/icon-512.png" width="16" alt="" /> [Miniflux](https://github.com/miniflux/v2) | Fast, simple feed reader without the clutter | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/jason5ng32/MyIP/main/public/logos/ios-logo-512.png" width="16" alt="" /> [MyIP](https://github.com/jason5ng32/MyIP) | Check your IP, DNS leaks and connection speed | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/n8n-io/n8n/master/packages/@n8n/backend-docs-site/public/favicon.svg" width="16" alt="" /> [n8n](https://github.com/n8n-io/n8n) | Connect your apps together and automate the boring bits | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/66196787?s=256" width="16" alt="" /> [NocoBase](https://github.com/nocobase/nocobase) | Build internal tools without writing code | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/nocodb/nocodb/develop/packages/nc-gui/public/pwa-512x512.png" width="16" alt="" /> [NocoDB](https://github.com/nocodb/nocodb) | Build databases in your browser, as easily as a spreadsheet |  |
| <img src="https://raw.githubusercontent.com/node-red/node-red/main/packages/node_modules/@node-red/editor-client/src/images/node-red-icon.svg" width="16" alt="" /> [Node-RED](https://github.com/node-red/node-red) | Wire up devices, APIs and services by dragging boxes around | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/NodeBB/NodeBB/master/public/logo.png" width="16" alt="" /> [NodeBB](https://github.com/NodeBB/NodeBB) | Forum with live replies, chat and plugins | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/asciimoo/nogon/master/webui/app/static/logo.png" width="16" alt="" /> [Nogon](https://github.com/asciimoo/nogon) | Search everything you've read on the web | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/gamosoft/NoteDiscovery/main/frontend/logo.svg" width="16" alt="" /> [NoteDiscovery](https://github.com/gamosoft/NoteDiscovery) | Markdown notes with links, tags and a graph view | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/binwiederhier/ntfy/main/web/public/static/images/ntfy.png" width="16" alt="" /> [ntfy](https://github.com/binwiederhier/ntfy) | Send notifications to your phone from any script or app | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/iib0011/omni-tools/main/public/apple-touch-icon.png" width="16" alt="" /> [OmniTools](https://github.com/iib0011/omni-tools) | Over a hundred small file and text tools |  |
| <img src="https://raw.githubusercontent.com/theonedev/onedev/main/server-core/src/main/java/io/onedev/server/web/img/logo.png" width="16" alt="" /> [OneDev](https://github.com/theonedev/onedev) | Git server with issues, code review and CI built in |  |
| <img src="https://raw.githubusercontent.com/lfnovo/open-notebook/main/logo.png" width="16" alt="" /> [Open Notebook](https://github.com/lfnovo/open-notebook) | Chat with your research, or turn it into a podcast | CapRover, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/thomiceli/opengist/master/public/img/opengist.svg" width="16" alt="" /> [Opengist](https://github.com/thomiceli/opengist) | Pastebin where every snippet is a Git repo |  |
| <img src="https://raw.githubusercontent.com/DuarteSantos8/openGym/main/website/brand/kit/icons/opengym-icon-rounded-512.png" width="16" alt="" /> [openGym](https://github.com/DuarteSantos8/openGym) | Gym tracker for your workouts, routines and body weight | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/OpenListTeam/Logo/main/logo.svg" width="16" alt="" /> [OpenList](https://github.com/OpenListTeam/OpenList) | All your cloud drives and storage in one place | CapRover |
| <img src="https://raw.githubusercontent.com/clusterzx/paperless-ai/main/src/web/public/logo.png" width="16" alt="" /> [Paperless-AI](https://github.com/clusterzx/paperless-ai) | AI that tags and titles your Paperless documents |  |
| <img src="https://avatars.githubusercontent.com/u/99562962" width="16" alt="" /> [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) | Scan, search and organise all your paperwork | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/193336953?s=256" width="16" alt="" /> [Papra](https://github.com/papra-hq/papra) | Archive for receipts, contracts and other paperwork | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Part-DB/Part-DB-server/master/public/icon/apple-touch-icon.png" width="16" alt="" /> [Part-DB](https://github.com/Part-DB/Part-DB-server) | Know which drawer every electronic part is in | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/pglombardo/PasswordPusher/master/app/assets/images/android-icon-192x192.png" width="16" alt="" /> [Password Pusher](https://github.com/pglombardo/PasswordPusher) | Share passwords as links that expire | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/phpipam/phpipam/master/public/css/images/favicon.png" width="16" alt="" /> [phpIPAM](https://github.com/phpipam/phpipam) | Keep track of subnets, VLANs and IP addresses | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/mtlynch/picoshare/master/handlers/static/android-chrome-384x384.png" width="16" alt="" /> [PicoShare](https://codefloe.com/mtlynch/picoshare) | Upload a file and get a direct link to it | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/pinry/pinry/master/pinry-spa/public/favicon.png" width="16" alt="" /> [Pinry](https://github.com/pinry/pinry) | Pin and share images on your own boards |  |
| <img src="https://raw.githubusercontent.com/plankanban/planka/master/client/public/logo512.png" width="16" alt="" /> [PLANKA](https://github.com/plankanban/planka) | Kanban boards for you and your team, a lot like Trello | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/5711322?s=256" width="16" alt="" /> [PlantUML Server](https://github.com/plantuml/plantuml-server) | Turn plain text into UML diagrams |  |
| <img src="https://avatars.githubusercontent.com/u/1191572?s=256" width="16" alt="" /> [PsiTransfer](https://github.com/psi-4ward/psitransfer) | Send big files with a link that expires | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/rcourtman/Pulse/main/docs/images/pulse-logo.svg" width="16" alt="" /> [Pulse](https://github.com/rcourtman/Pulse) | Monitor Proxmox, Docker and servers on one page |  |
| <img src="https://codeberg.org/readeck/readeck/raw/branch/main/web/media/logo-square.svg" width="16" alt="" /> [Readeck](https://codeberg.org/readeck/readeck) | Save web pages to read later |  |
| <img src="https://raw.githubusercontent.com/dedicatedcode/reitti/main/src/main/resources/static/img/logo-256x256.png" width="16" alt="" /> [Reitti](https://github.com/dedicatedcode/reitti) | Your own private location history, on a map | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/20958263?s=256" width="16" alt="" /> [RSS-Bridge](https://github.com/RSS-Bridge/rss-bridge) | Make RSS feeds for sites that don't have one |  |
| <img src="https://raw.githubusercontent.com/DIYgod/RSSHub/master/public/logo.png" width="16" alt="" /> [RSSHub](https://github.com/DIYgod/RSSHub) | RSS feeds for thousands of sites without one |  |
| <img src="https://raw.githubusercontent.com/rustfs/console/main/app/icon.svg" width="16" alt="" /> [RustFS](https://github.com/rustfs/rustfs) | S3-compatible storage for your files and apps | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/rustrak/rustrak/main/apps/dashboard/public/apple-touch-icon.png" width="16" alt="" /> [Rustrak](https://github.com/rustrak/rustrak) | Error tracking that works with the Sentry SDKs | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/IgnisDa/ryot/main/apps/frontend/public/icons/maskable_icon_x512.png" width="16" alt="" /> [Ryot](https://github.com/IgnisDa/ryot) | Track what you watch, read, play and train | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/searxng/searxng/master/searx/static/themes/simple/img/512.png" width="16" alt="" /> [SearXNG](https://github.com/searxng/searxng) | Private search that asks Google, Bing and the rest for you |  |
| <img src="https://raw.githubusercontent.com/seerr-team/seerr/develop/public/android-chrome-512x512.png" width="16" alt="" /> [Seerr](https://github.com/seerr-team/seerr) | Let people request films and shows |  |
| <img src="https://raw.githubusercontent.com/SillyTavern/SillyTavern/release/public/img/apple-icon-512x512.png" width="16" alt="" /> [SillyTavern](https://github.com/SillyTavern/SillyTavern) | Chat with AI characters and write long stories | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/silverbulletmd/silverbullet/main/client/images/logo.png" width="16" alt="" /> [SilverBullet](https://github.com/silverbulletmd/silverbullet) | Markdown notes you can program |  |
| <img src="https://raw.githubusercontent.com/siyuan-note/siyuan/master/app/src/assets/icon-mac.png" width="16" alt="" /> [SiYuan](https://github.com/siyuan-note/siyuan) | Notes made of blocks you can link anywhere | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/snapotter-hq/SnapOtter/main/apps/web/public/logo.png" width="16" alt="" /> [SnapOtter](https://github.com/snapotter-hq/SnapOtter) | Over 200 tools for images, PDFs, video and audio | CapRover, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/the-djmaze/snappymail/master/snappymail/v/0.0.0/static/apple-touch-icon.png" width="16" alt="" /> [SnappyMail](https://github.com/the-djmaze/snappymail) | Webmail for your own mail server |  |
| <img src="https://raw.githubusercontent.com/grokability/snipe-it/master/public/img/snipe-logo-bug.png" width="16" alt="" /> [Snipe-IT](https://github.com/grokability/snipe-it) | Keep track of laptops, licences and who has what | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/CodeWithCJ/SparkyFitness/main/custom_components/sparkyfitness/brand/icon.png" width="16" alt="" /> [SparkyFitness](https://github.com/CodeWithCJ/SparkyFitness) | Track food, exercise, sleep and weight | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/spliit-app/spliit/main/public/logo.svg" width="16" alt="" /> [Spliit](https://github.com/spliit-app/spliit) | Split shared costs, no accounts needed | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Donkie/Spoolman/master/client_v2/static/favicon.svg" width="16" alt="" /> [Spoolman](https://github.com/Donkie/Spoolman) | Keep track of your 3D printer filament |  |
| <img src="https://raw.githubusercontent.com/Stirling-Tools/Stirling-PDF/main/docs/stirling.svg" width="16" alt="" /> [Stirling PDF](https://github.com/Stirling-Tools/Stirling-PDF) | Edit, convert, merge and sign PDFs in your browser | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/super-productivity/super-productivity/master/src/assets/icons/icon-512x512.png" width="16" alt="" /> [Super Productivity](https://github.com/super-productivity/super-productivity) | To-do list with time tracking built in |  |
| <img src="https://raw.githubusercontent.com/we-promise/sure/main/public/android-chrome-512x512.png" width="16" alt="" /> [Sure](https://github.com/we-promise/sure) | Your whole net worth in one place | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/syncthing/syncthing/main/assets/logo-only.svg" width="16" alt="" /> [Syncthing](https://github.com/syncthing/syncthing) | Keep folders in sync between your own devices | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/TandoorRecipes/recipes/develop/cookbook/static/assets/logo_color_512.png" width="16" alt="" /> [Tandoor Recipes](https://github.com/TandoorRecipes/recipes) | Keep your recipes, plan meals and write shopping lists | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/teableio/teable/develop/apps/nextjs-app/public/images/favicon/favicon.svg" width="16" alt="" /> [Teable](https://github.com/teableio/teable) | Spreadsheet-style database, like Airtable | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/sismics/docs/master/docs-web/src/main/webapp/src/img/icons/icon-384x384.png" width="16" alt="" /> [Teedy](https://github.com/sismics/docs) | Tag, search and share your scanned documents | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/Termix-SSH/Termix/main/public/icon.svg" width="16" alt="" /> [Termix](https://github.com/Termix-SSH/Termix) | SSH terminal and server manager in the browser |  |
| <img src="https://raw.githubusercontent.com/tolgee/tolgee-platform/main/webapp/public/favicon.svg" width="16" alt="" /> [Tolgee](https://github.com/tolgee/tolgee-platform) | Translate your app's text, right in the app | ZimaOS, CasaOS |
| <img src="https://avatars.githubusercontent.com/u/5444419?s=256" width="16" alt="" /> [transfer.sh](https://github.com/dutchcoders/transfer.sh) | Share files from the command line | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/liketrek/TREK/main/client/public/icons/icon.svg" width="16" alt="" /> [TREK](https://github.com/liketrek/TREK) | Plan trips together on a map |  |
| <img src="https://raw.githubusercontent.com/TriliumNext/Trilium/main/apps/client/src/assets/icon-color.svg" width="16" alt="" /> [Trilium Notes](https://github.com/TriliumNext/Trilium) | Build a big, organised collection of notes |  |
| <img src="https://raw.githubusercontent.com/chrisvel/tududi/main/public/apple-touch-icon.png" width="16" alt="" /> [tududi](https://github.com/chrisvel/tududi) | Organise life into areas, projects and tasks | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/umami-software/umami/master/public/apple-touch-icon.png" width="16" alt="" /> [Umami](https://github.com/umami-software/umami) | Privacy-friendly website stats, without the cookies | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/louislam/uptime-kuma/master/public/icon.svg" width="16" alt="" /> [Uptime Kuma](https://github.com/louislam/uptime-kuma) | Get told when a website or server goes down |  |
| <img src="https://raw.githubusercontent.com/verdaccio/verdaccio/master/packages/ui-components/src/components/Logo/img/logo.svg" width="16" alt="" /> [Verdaccio](https://github.com/verdaccio/verdaccio) | Private npm registry and cache |  |
| <img src="https://raw.githubusercontent.com/go-vikunja/vikunja/main/frontend/public/images/icons/android-chrome-512x512.png" width="16" alt="" /> [Vikunja](https://github.com/go-vikunja/vikunja) | To-do lists and projects, on your own or with other people | CapRover, ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/muety/wakapi/master/static/assets/images/icon-192x192.png" width="16" alt="" /> [Wakapi](https://github.com/muety/wakapi) | See how long you spend coding, and on what | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/ellite/wallos/main/images/icon/android-chrome-512x512.png" width="16" alt="" /> [Wallos](https://github.com/ellite/wallos) | Keep an eye on your subscriptions |  |
| <img src="https://raw.githubusercontent.com/sassanix/Warracker/main/frontend/img/favicon-512x512.png" width="16" alt="" /> [Warracker](https://github.com/sassanix/Warracker) | Never lose a receipt or miss a warranty | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/sbondCo/Watcharr/dev/static/logo-sqre.png" width="16" alt="" /> [Watcharr](https://github.com/sbondCo/Watcharr) | Keep a list of what you've watched |  |
| <img src="https://raw.githubusercontent.com/lovasoa/whitebophir/master/client-data/apple-touch-icon.png" width="16" alt="" /> [WBO](https://github.com/lovasoa/whitebophir) | Whiteboard that everyone can draw on at once |  |
| <img src="https://raw.githubusercontent.com/FuzzyGrim/Yamtrack/dev/src/static/favicon/android-chrome-512x512.png" width="16" alt="" /> [Yamtrack](https://github.com/FuzzyGrim/Yamtrack) | Track films, shows, games, books and anime | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/YOURLS/YOURLS/master/images/favicon.svg" width="16" alt="" /> [YOURLS](https://github.com/YOURLS/YOURLS) | Make your own short links, with click stats | ZimaOS, CasaOS |
| <img src="https://raw.githubusercontent.com/diced/zipline/trunk/public/favicon-512x512.png" width="16" alt="" /> [Zipline](https://github.com/diced/zipline) | Host your screenshots and files, with short links | ZimaOS, CasaOS |
<!-- /apps -->

---

## Adding an app

Each app is two files in `apps/<name>`: a normal `compose.yml` that runs it, and an `app.yml` with its details, settings and a note. The build does the rest. The [contributing guide](CONTRIBUTING.md) has the details, or just [request an app](https://github.com/NotAFlightRisk/selfhosted-templates/issues/new?template=request_app.yml) if you'd rather someone else wrote it.

---

## Development

You'll need [Python](https://www.python.org/) 3.11 or newer, and [Docker](https://docs.docker.com/get-docker/) to start the apps.

```bash
git clone git@github.com:NotAFlightRisk/selfhosted-templates.git
cd selfhosted-templates
python3 -m venv .venv && . .venv/bin/activate
pip install -r scripts/requirements.txt
```

Then the scripts you'll want:

```bash
python scripts/build.py --check     # check every app
python scripts/build.py --out dist  # build everything into dist/, to try it out
python scripts/smoke.py wallos      # start an app in Docker with its defaults, check it answers
                                    # (add --as dokploy to try the version that Dokploy gets)
python scripts/validate.py          # run what we build past each platform's own checks
python scripts/online.py            # check logos and image tags
python -m unittest discover -s tests
```

CI runs those checks and `ruff`, smoke tests whichever apps a PR touches, and makes sure nobody's renamed anything that people have already deployed. After a merge, `templates.json` and the tables above get updated (so leave them out of your PR), and the website gets everything the build makes.

---

## Credits

##### Contributors

[![contributors badge](https://readme-contribs.as93.net/contributors/NotAFlightRisk/selfhosted-templates?shape=squircle)](https://github.com/NotAFlightRisk/selfhosted-templates/graphs/contributors)

The apps themselves belong to their authors, and each template links back to its source

---

<!-- License + Copyright -->
<p  align="center">
  <a href="https://github.com/NotAFlightRisk"><img width="64" src="https://pixelflare.cc/iain/gif/penguin-dance.gif" /></a><br>
  <sup>
    <i>Licensed under <a href="../LICENSE">MIT</a>, © <a href="https://peng.ly">NotAFlightRisk</a> 2026</i>
  </sup>
</p>

<!--
oooh, hello there! hope you're having a nice day :)
   |\__      |\___
 (:> __)X  (:o ___(
   |/        |/
-->
