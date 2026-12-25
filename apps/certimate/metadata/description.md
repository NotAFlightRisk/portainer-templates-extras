Gets SSL certificates from Let's Encrypt and other CAs, renews them on a schedule and copies them to wherever they're used, like servers over SSH, Kubernetes, CDNs and load balancers, all set up as visual workflows.

Open `http://<your-host>:8290` and log in with the admin email and password. Both only count on the first start, so to change them later, go to Settings --> Account.

Certificates come from workflows: add your DNS provider's API key under Credentials, then go to Workflows --> Create workflow, pick the standard template and fill in each step. Go for the DNS-01 challenge, since HTTP-01 has to put a file on the website you want the certificate for. Schedules run on UTC, whatever your time zone.

Everything's in the `certimate-data` folder, private keys and API keys included, so back it up and keep this off the open internet. The page checks GitHub for new versions.

Docs: https://docs.certimate.me/en-US/
