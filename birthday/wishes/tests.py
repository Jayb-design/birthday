from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    EMAIL_HOST="smtp.example.test",
    EMAIL_HOST_USER="sender@example.test",
    EMAIL_HOST_PASSWORD="test-password",
    DEFAULT_FROM_EMAIL="sender@example.test",
    WISH_RECIPIENT_EMAIL="salma@example.test",
)
class SubmitWishTests(TestCase):
    url = "/api/wishes/"

    def setUp(self):
        cache.clear()

    def test_health_check_reports_ready(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_valid_wish_is_emailed_to_configured_recipient(self):
        response = self.client.post(
            self.url,
            {"name": "A friend", "message": "Happy birthday!"},
            content_type="application/json",
            REMOTE_ADDR="192.0.2.1",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["salma@example.test"])
        self.assertIn("A friend", mail.outbox[0].body)
        self.assertIn("Happy birthday!", mail.outbox[0].body)

    def test_invalid_json_is_rejected(self):
        response = self.client.post(
            self.url, b"{", content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(len(mail.outbox), 0)

    def test_unconfigured_recipient_returns_service_unavailable(self):
        with override_settings(WISH_RECIPIENT_EMAIL=""):
            response = self.client.post(
                self.url,
                {"name": "A friend", "message": "Happy birthday!"},
                content_type="application/json",
            )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(len(mail.outbox), 0)

    def test_sender_is_rate_limited(self):
        responses = [
            self.client.post(
                self.url,
                {"name": "A friend", "message": "Happy birthday!"},
                content_type="application/json",
                REMOTE_ADDR="192.0.2.2",
            )
            for _ in range(6)
        ]

        self.assertEqual([response.status_code for response in responses[:5]], [201] * 5)
        self.assertEqual(responses[5].status_code, 429)
        self.assertEqual(len(mail.outbox), 5)

    def test_pages_origin_is_allowed_by_cors(self):
        response = self.client.options(
            self.url,
            HTTP_ORIGIN="https://jayb-design.github.io",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Access-Control-Allow-Origin"],
            "https://jayb-design.github.io",
        )
