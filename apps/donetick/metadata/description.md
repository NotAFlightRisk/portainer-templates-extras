Chore and task tracker for households, with natural-language scheduling, assignee rotation, subtasks, points and rewards, labels, NFC tags and a calendar feed.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

Open `http://<your-host>:2021` and click Create one. Sign-ups stay open: everyone makes their own account, then asks to join your circle with the code under Settings --> Circle Settings, where you accept them. Once everyone's in, add `DONETICK_DISABLE_SIGNUP` = `true` to its settings and update the stack.

Crash reports and usage analytics stay off unless you tick them on the screen after signing up. Photo attachments and avatars need S3-compatible storage set up as their storage docs say, and uploads fail without it. The phone apps only connect over HTTPS with a real certificate, so they need a proxy in front.

The SQLite database lives in the `donetick-donetick-data` folder, and the generated login secret and settings (`selfhosted.yaml`) in `donetick-config`.

Docs: https://docs.donetick.com/getting-started/
