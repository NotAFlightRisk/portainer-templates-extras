Online booking site for appointments: customers pick a service, a provider and a free slot, and you manage it all from a calendar with working hours, breaks and holidays per provider. Syncs with Google or CalDAV calendars.

Runtipi fills in the address itself, so skip any bits about setting it. It uses your server's IP address, or the app's domain if you give it one, so open it on that.

The address has to be exactly what you'll type in the browser, like `http://192.168.1.20:8580`: the port you're using, and no slash at the end. Easy!Appointments builds every page and link from it, so if it's wrong the front page sends you off to that address instead, and any page you do reach has no styling and buttons that do nothing. To fix it, change the address in its settings and redeploy.

Then open `/index.php/installation` on that address straight away, as whoever fills in that form first becomes the admin. Go there directly: once it's been opened, the front page says Database Migration Required until the install's done. It adds a sample service, provider and customer, so rename or delete those first. Customers book at the address itself, and you log in at `/index.php/login`.

Nothing gets emailed until you add `EASYAPPOINTMENTS_SMTP_HOST`, `EASYAPPOINTMENTS_SMTP_USER` and `EASYAPPOINTMENTS_SMTP_PASSWORD` to its settings and update the stack (plus `EASYAPPOINTMENTS_SMTP_PORT` if it isn't 587, and `EASYAPPOINTMENTS_SMTP_SECURITY` = `ssl` for port 465). Emails come from the company email you set at install.

Everything lives in MariaDB, in the `db-data` folder, with logins and backups in `easyappointments-storage`.

Docs: https://github.com/alextselegidis/easyappointments/tree/main/docs
