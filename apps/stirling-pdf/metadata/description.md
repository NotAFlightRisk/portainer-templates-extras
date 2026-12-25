PDF toolbox with 50-odd tools for editing, merging, splitting, compressing, converting, signing, redacting and running OCR on files. It all runs on your own server, and there's an API for doing it from scripts.

Open `http://<your-host>:8360` and log in with your username (it's `admin` if you left that blank) and password. They're only read on the first start, which can take a few minutes on a slow server, so change the password in the app after that. You can add up to four more people for free, and any more than that needs a paid licence.

Files stay in your browser until you pick Save to server, which puts them in the `stirling-pdf-storage` folder. Accounts and settings are in `stirling-pdf-configs`, and saved signatures are in `stirling-pdf-custom`.

OCR knows English, French, German, Portuguese and Simplified Chinese. For another language, copy its `.traineddata` file into the `stirling-pdf-tessdata` folder and restart it.

Usage stats are off, unless you add `STIRLING_ANALYTICS` to its settings, set to `true`. It works fine over plain http.

Docs: https://docs.stirlingpdf.com
