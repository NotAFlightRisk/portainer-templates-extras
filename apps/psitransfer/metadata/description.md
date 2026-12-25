File sharing in the WeTransfer mould: drop in files, pick how long they last, and send the link. Big uploads resume after a dropped connection, downloads come as single files, zip or tar.gz, and links can be one-time or password protected.

Open `http://<your-host>:3030`, enter the upload password, drop in some files, pick a retention and hit Upload. The download link works for anyone who has it, no password needed unless you set one on that upload under Settings. Uploads last a week by default, and anything still there after 75 days is deleted whatever was picked. If you set an admin password, `/admin` lists every upload with its size and downloads. Files live as plain files in the `psitransfer-data` folder, so they survive updates. To change either password, edit it in its settings and redeploy.

Docs: https://github.com/psi-4ward/psitransfer/blob/master/docs/configuration.md
