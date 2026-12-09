# Birthday wish email backend

This Django service emails each submitted wish to the address configured in
`WISH_RECIPIENT_EMAIL`. SMTP credentials and the Django secret key must stay in
environment variables; never commit `.env` or paste mail credentials into the
website.

## Local setup

From this directory, copy `.env.example` to `.env`, then set the SMTP values
from your email provider and the recipient address. With Python and the
requirements installed, run:

```powershell
python -m pip install -r requirements.txt
python manage.py check
python manage.py test wishes
python manage.py runserver
```

The browser page also needs its `CONFIG.messageApi` set to the absolute URL of
this service ending in `/api/wishes/`. Until that URL is configured, the form
will clearly report that sending is not configured.

## Deploying the API

Create a Render Blueprint from the repository root using `render.yaml`. The
Blueprint installs and starts the service, generates a Django secret, and
prompts for the private email settings. For Gmail, use a Google App Password
as `EMAIL_HOST_PASSWORD`, not your normal account password. Google requires
2-Step Verification to create an App Password.

After deployment, set `CONFIG.messageApi` in both `index.html` and
`birthday.html` to `https://<api-host>/api/wishes/`, then publish the updated
site. The Render API host is configured in `ALLOWED_HOSTS`; if Render assigns a
different hostname, update that setting. The service limits each IP address to
five submissions per ten minutes.
