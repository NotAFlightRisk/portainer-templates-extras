Newsletter and mailing list manager with sign-up forms, templates, a drag and drop editor, a public archive, and stats for opens and clicks. It sends through any SMTP server.

Open `http://<your-host>:8540`, click Login, and use your username (it's `admin` if you left that blank) and password. They're only used to make that account, so change them under Users after that.

Before you send anything, go to Settings --> General and set the Root URL to the address you open it on, like `http://192.168.1.20:8540`. Pictures and the unsubscribe links in your emails all use it. Your readers need to be able to open that address too, so if they're not on your network then it has to be a public one. Your mail server goes under Settings --> SMTP.

The front page is public, with a sign-up form for any list that you've made public, and an archive of the emails you've chosen to publish. Both can be turned off in the settings.

It checks for new versions once a day, which you can turn off under Settings --> General. Your lists and settings are in the `listmonk-db` folder, and uploads are in `listmonk-uploads`.

Docs: https://listmonk.app/docs/
