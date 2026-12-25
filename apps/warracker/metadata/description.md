Warranty tracker for keeping receipts, manuals and serial numbers with each thing you've bought, and seeing what's about to run out, with reminders through Apprise or email and sharing between users.

Open `http://<your-host>:8005` and register, and the first account becomes the admin. It can show a 502 for the first minute while the backend starts. Sign-ups stay open to anyone who can reach it until the admin switches off Registration Enabled under Settings --> Site Settings.

Warranties live in the `warracker-db` folder, and receipts, manuals and photos in `warracker-uploads`, along with the login secret it makes on first start.

Reminders can go to Discord, Telegram and the like through Apprise, which the admin sets up in the settings, while email reminders need SMTP settings that this template leaves out. No analytics, and the only thing it fetches from elsewhere is the About page checking GitHub for new versions.

Docs: https://github.com/sassanix/Warracker
