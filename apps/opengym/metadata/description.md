Workout and body weight tracker: plan routines, log your sets, and see your progress and which muscles you've trained. Imports from Strong, Hevy and FitNotes, and has pictures for every exercise.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:8120`: the port you're using, and no slash at the end. openGym won't save anything from another address, so if it's wrong you can't make a profile, and it tells you which address it wants instead. To fix it, change the address in its settings and redeploy.

Then open it and create a profile straight away, as the first one is the admin. Passkeys only work over HTTPS, so on plain http it asks for a password instead. **Continue without account** only saves to that browser, and not to your server.

Anyone who can open the page can sign up. To stop that, make your own profile first, then add `OPENGYM_INVITE_ONLY` to its settings, set to `1`, and redeploy. You can then make invite codes under Settings --> Account --> Admin dashboard. The AI coach is in there too. It's off until you give it an API key, or the address of a local model like Ollama.

Everything lives in the `opengym-data` folder. No analytics, and the pictures of the exercises come with the app.

Docs: https://github.com/DuarteSantos8/openGym/blob/main/docs/SELF_HOSTING.md
