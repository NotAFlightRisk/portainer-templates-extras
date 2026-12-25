Git server that works a lot like GitHub but is light enough for a small server. Has issues, pull requests with code review, wikis, project boards, package registries, and mirrors of repos from elsewhere.

Open `http://<your-host>:3250` straight away, since whoever gets there first sets it up. Leave the database and the ports as they are, and check that **Gitea Website URL** is the address you'll really use. Then make your admin account under **Administrator Account Settings** at the bottom. The install can take up to a minute.

Anyone who can reach it can sign up, unless you tick **Only administrators can create user accounts** on that page. People can see public repos without logging in, and there's a box to stop that too.

Git over SSH is on port 2223 (or whichever you picked), once you've added a key in your settings. If you move Gitea to a new address later, add `GITEA__server__ROOT_URL` to its settings, like `https://git.example.com/`, or the SSH links and emails will keep the old one.

Repos, the database and settings are all in the `gitea-data` folder. Gitea Actions needs a runner, which isn't included. It checks gitea.com for new versions, unless you untick that during setup.

Docs: https://docs.gitea.com
