import hashlib
import json
import logging
from smtplib import SMTPException

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

logger = logging.getLogger(__name__)

MAX_NAME_LENGTH = 40
MAX_MESSAGE_LENGTH = 300
RATE_LIMIT = 5
RATE_WINDOW_SECONDS = 600


@require_GET
def health_check(request):
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_POST
def submit_wish(request):
    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Request body must be valid JSON."}, status=400)

    if not isinstance(payload, dict):
        return JsonResponse({"error": "Request body must be a JSON object."}, status=400)

    name = payload.get("name")
    message = payload.get("message")
    if not isinstance(name, str) or not isinstance(message, str):
        return JsonResponse({"error": "Name and message are required."}, status=400)

    name = name.strip()
    message = message.strip()
    if (
        not name
        or len(name) > MAX_NAME_LENGTH
        or "\r" in name
        or "\n" in name
        or not message
        or len(message) > MAX_MESSAGE_LENGTH
    ):
        return JsonResponse(
            {"error": "Name must be 1–40 characters and message 1–300 characters."},
            status=400,
        )

    if not all(
        (
            settings.EMAIL_HOST,
            settings.EMAIL_HOST_USER,
            settings.EMAIL_HOST_PASSWORD,
            settings.DEFAULT_FROM_EMAIL,
            settings.WISH_RECIPIENT_EMAIL,
        )
    ):
        logger.error("Wish email delivery is not configured.")
        return JsonResponse(
            {"error": "Email delivery is not configured yet."}, status=503
        )

    client_ip = request.META.get("REMOTE_ADDR", "unknown")
    rate_key = "wish-email:" + hashlib.sha256(client_ip.encode("utf-8")).hexdigest()
    if cache.add(rate_key, 1, timeout=RATE_WINDOW_SECONDS):
        request_count = 1
    else:
        request_count = cache.incr(rate_key)
    if request_count > RATE_LIMIT:
        return JsonResponse(
            {"error": "Too many messages. Please try again in a few minutes."},
            status=429,
        )

    email_body = f"New birthday wish for Salma\n\nFrom: {name}\n\n{message}"
    try:
        sent = send_mail(
            subject=f"New birthday wish from {name}",
            message=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.WISH_RECIPIENT_EMAIL],
            fail_silently=False,
        )
    except (OSError, SMTPException):
        logger.exception("Could not send a birthday wish email.")
        return JsonResponse(
            {"error": "Email could not be sent. Please try again later."}, status=502
        )

    if sent != 1:
        logger.error("Email backend did not confirm delivery of the birthday wish.")
        return JsonResponse(
            {"error": "Email could not be sent. Please try again later."}, status=502
        )

    return JsonResponse({"message": "Your birthday wish was emailed."}, status=201)
