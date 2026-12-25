Vehicle maintenance and fuel tracker: log services, repairs, fuel-ups, taxes and odometer readings for each car, attach receipts, and get reminders when something's due.

Open `http://<your-host>:8180`. There's no login out of the box, so anyone who can reach it can see and change everything until you turn one on under Settings --> Admin --> Enable Authentication, which sets up the root account. Vehicles, records, uploaded receipts and settings live in the `lubelogger-data` folder, and `lubelogger-DataProtection-Keys` keeps everyone logged in across updates. The server checks GitHub for new versions and its sponsor list.

Docs: https://docs.lubelogger.com
