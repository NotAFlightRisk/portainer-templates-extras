Git server with the rest of the workflow built in: issues and kanban boards, pull requests with code review, code search, package registries and CI/CD pipelines, all in one container.

Open `http://<your-host>:6610` straight away, since whoever gets there first makes the admin account. The second step asks for the **Server URL** and fills in `localhost`, so change it to the address you'll really use, like `http://192.168.1.20:6610`, or the clone links will be wrong. Git over SSH is on port 6611 (or whichever you picked).

Anyone who can reach it can sign up, though they can't see or create any projects until you let them. Turn that off under Administration --> Security Settings.

Builds need somewhere to run, and that's left out as it would mean handing over your Docker socket. To use them, add an agent under Administration --> Agents, then a Remote Docker Executor under Job Executors. It can use up to half of your RAM, and adding `ONEDEV_MAX_MEMORY_PERCENT` to its settings, set to something like `20`, brings that down once you update the stack.

Repos, the database and settings are all in the `onedev-onedev` folder. Your browser checks onedev.io for updates, which you can turn off in System Settings.

Docs: https://docs.onedev.io
