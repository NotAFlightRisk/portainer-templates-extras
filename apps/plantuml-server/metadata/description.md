Web editor and rendering server for PlantUML, turning plain-text descriptions into sequence, class, component and other diagrams as PNG, SVG or ASCII, with a link for each one you can embed in docs and wikis.

Open `http://<your-host>:8380`. There's no login and nothing saved on the server, since each diagram is encoded into its own address, so bookmark or share the page's address to keep one. The link above the editor renders it straight into a doc or wiki, and swapping `/png/` for `/svg/` gives you an SVG. PNGs get cut off at 4096 pixels across while SVGs don't, so for bigger ones add `PLANTUML_LIMIT_SIZE` (say `16384`) to its settings and update the stack. Includes work from public web addresses, but not from local files or your own network.

Docs: https://plantuml.com/server
