Document signing, like DocuSign but on your own server. Drag signature, date and text fields onto a PDF, send it to one or more people, and they fill it in and sign it from any browser. Has reusable templates and an API.

Open `http://<your-host>:8620` straight away, since whoever gets there first makes the admin account. It asks for the app's address too, and every signing link starts with that, so give it one that the people signing can open. You can change it later under Settings --> Account.

It works without email, as you can copy a signing link and send it to someone yourself. To have it send them for you, add your mail server under Settings --> Email. Text messages and anything marked Pro need a paid plan.

Everything's in the `docuseal-data` folder, which is the database, your documents and its secret key.

Docs: https://www.docuseal.com/docs
