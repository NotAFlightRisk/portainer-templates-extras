File converter for over a thousand formats, covering images, documents, audio, video and ebooks.

Open `http://<your-host>:3000` and create your account straight away, since the first visitor gets it and sign-ups close after that. Uploads and the database live in the `convertx-data` volume. It's a big image (LibreOffice, TeX and Calibre are all in there), so the first pull takes a while. If there's no `JWT_SECRET` in its settings, you'll be logged out whenever it restarts, so add one if you need to (`openssl rand -hex 32`).

Docs: https://github.com/C4illin/ConvertX#readme
