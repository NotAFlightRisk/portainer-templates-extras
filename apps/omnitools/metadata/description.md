Toolbox of over a hundred small utilities for images, PDFs, video, audio, text, JSON, CSV and lists, like resizing, compressing, merging, trimming and converting, all run in your browser so files never reach the server.

Open `http://<your-host>:8920`. There's no login and nothing to back up, since every tool works on your files inside the browser. Over plain http from another machine, the video, audio and GIF tools fail and the copy buttons do nothing, because the browser only allows what they need on HTTPS or `localhost`. Everything else, PDFs and images included, works fine, and Download still saves results. Put it behind an HTTPS reverse proxy and they all work. Those video and audio tools fetch ffmpeg from unpkg.com, PDF compression fetches Ghostscript from a CDN, and icons load from api.iconify.design.

Docs: https://github.com/iib0011/omni-tools
