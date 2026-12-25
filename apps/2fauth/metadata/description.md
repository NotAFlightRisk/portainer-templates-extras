Web app for your two-factor authentication codes, a self-hosted stand-in for Google Authenticator: add accounts by scanning or uploading their QR codes, then copy codes from any browser.

Keep the app key the same from then on, as it signs logins and encrypts your codes if you turn on encryption. Then open `http://<your-host>:8200` and register: the first account becomes the admin. Anyone who can reach it can register after that, so once you're in, tick Disable registration under Admin panel --> Authentication (the menu under your email).

Scanning a QR code with the camera and passkeys both need HTTPS, so behind plain http you'll be uploading QR screenshots and signing in with a password. For passkeys, also add `TWOFAUTH_URL` to its settings, set to the HTTPS address you open it on, like `https://2fa.example.com` (no slash at the end), or it refuses to register them.

Everything lives in the `2fauth-data` folder, and since that's every 2FA secret you've got, back it up.

Docs: https://docs.2fauth.app
