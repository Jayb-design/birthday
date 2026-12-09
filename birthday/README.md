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

The browser page is preconfigured to use this service's `/api/wishes/`
endpoint. If the Render service hostname changes, update `CONFIG.messageApi`
in both `index.html` and `birthday.html`.

## Render setup

The existing Render Web Service uses Docker and builds from the repository
root. The root `Dockerfile` installs this backend and starts Gunicorn. The
service URL is `https://birthday-wwa6.onrender.com`; the website is configured
to submit wishes to its `/api/wishes/` endpoint.

Set these variables in the Render service's Environment settings:

- `DEBUG=false`
- `DJANGO_SECRET_KEY`: a newly generated random secret
- `ALLOWED_HOSTS=birthday-wwa6.onrender.com`
- `EMAIL_HOST=smtp.gmail.com`, `EMAIL_PORT=587`, `EMAIL_USE_TLS=true`,
  `EMAIL_USE_SSL=false`
- `EMAIL_HOST_USER` and `DEFAULT_FROM_EMAIL`: your Gmail address
- `EMAIL_HOST_PASSWORD`: a Google App Password, not your Gmail password
- `WISH_RECIPIENT_EMAIL`: the address that should receive wishes

Google requires 2-Step Verification to create an App Password. Keep all
secrets in Render's environment settings, never in the repository. The service
limits each IP address to five submissions per ten minutes.
