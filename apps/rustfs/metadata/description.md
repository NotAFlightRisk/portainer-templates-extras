S3-compatible object storage written in Rust, an open-source alternative to MinIO, with a web console for browsing buckets and managing users, policies and access keys.

Open the console at `http://<your-host>:9011` and log in with the admin user as the account (`admin` unless you changed it) and the secret key as the key. S3 clients and SDKs go to `http://<your-host>:9010`, with path-style addressing and region `us-east-1`. Buckets start private.

Rather than hand the admin's keys to other apps, make them their own user under Users. Changing the secret key in its settings and redeploying changes the admin's password, and other users carry on as they were.

Everything lives in the `rustfs-data` folder, as a single drive with no redundancy, so back it up like any other data.

Docs: https://docs.rustfs.com/installation/docker/
