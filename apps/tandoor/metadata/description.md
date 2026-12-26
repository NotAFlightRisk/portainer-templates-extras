Recipe manager for your whole household. Imports recipes from websites and other apps, scales the ingredients, plans your meals, and turns them into a shopping list that everyone can tick off.

The first start takes a couple of minutes, and you'll get an error page until it's done. Then open `http://<your-host>:8640` and make the admin account straight away, since anyone who gets there first can.

Nobody else can sign up after that, unless you send them an invite link from Database --> Invite Link. That also lets them see your recipes. To let anyone join, with a space of their own, add `TANDOOR_SIGNUPS` set to `1` to its settings.

Your recipes are in the `tandoor-db` folder, and their pictures in `tandoor-media`. Anyone who has the exact link to a picture can open it without logging in.

Docs: https://docs.tandoor.dev/install/docker/
