Job application tracker that writes a resume and cover letter to match each posting, with a local AI model or your own API key. It also searches job boards, scores how well you fit, and shows where each application is up to.

Open `http://<your-host>:3750` and sign in with the password, there's no username as it's made for one person. A setup guide walks you through picking an AI, importing your resume and choosing where to look for jobs, and you can skip any of it: tracking applications works without an AI.

For Ollama on the same machine, use `http://host.docker.internal:11434` as the server address, and have Ollama listen on more than localhost. With a hosted AI, your profile and the postings go to that provider. Connecting Gmail or Google Calendar needs Dossier to be on a domain with HTTPS, as Google won't accept a plain IP address.

To change the password later, edit it in its settings and redeploy. Keep the secret the same, or you'll have to enter your API keys again. Everything lives in the `dossier-data` folder, including a backup made each night. It asks before sending any usage stats, but it does check GitHub for new versions and the project's own server for notices.

Docs: https://github.com/AienTech/dossier/wiki
