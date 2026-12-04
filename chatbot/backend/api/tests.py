from types import SimpleNamespace
from unittest.mock import patch

from django.test import override_settings
from google.genai import errors
from rest_framework.test import APITestCase

from api.views import _generate_gemini_reply


class ChatApiTests(APITestCase):
    url = "/api/chat/"

    def setUp(self):
        self.payload = {
            "message": "Summarize price trends in Wakad.",
            "dataset": [
                {
                    "year": 2024,
                    "area": "Wakad",
                    "avgPrice": 7800,
                    "demand": 88,
                    "avgSize": 1150,
                    "transactions": 580,
                }
            ],
            "history": [{"text": "Tell me about Wakad.", "isUser": True}],
        }

    def test_chat_sends_dataset_and_history_to_gemini(self):
        with override_settings(GEMINI_API_KEY="test-key"), patch(
            "api.views._generate_gemini_reply",
            return_value="Prices increased in the supplied Wakad data.",
        ) as generate_reply:
            response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data,
            {"reply": "Prices increased in the supplied Wakad data."},
        )
        prompt = generate_reply.call_args.args[0]
        self.assertIn('"area": "Wakad"', prompt)
        self.assertIn("Tell me about Wakad.", prompt)

    def test_chat_rejects_invalid_dataset(self):
        payload = {**self.payload, "dataset": []}

        response = self.client.post(self.url, payload, format="json")

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)

    @override_settings(GEMINI_API_KEY="")
    def test_chat_reports_missing_gemini_configuration(self):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", response.data["error"])

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("api.views._generate_gemini_reply", side_effect=RuntimeError("provider unavailable"))
    def test_chat_reports_provider_failure(self, generate_reply):
        response = self.client.post(self.url, self.payload, format="json")

        self.assertEqual(response.status_code, 502)
        self.assertIn("try again", response.data["error"])
        self.assertEqual(generate_reply.call_count, 1)

    @override_settings(
        GEMINI_API_KEY="test-key",
        GEMINI_MODEL="gemini-3.8-flash",
        GEMINI_FALLBACK_MODEL="gemini-3-flash-preview",
    )
    @patch("google.genai.Client")
    def test_chat_retries_with_fallback_for_model_unavailable(self, client_class):
        client = client_class.return_value
        client.models.generate_content.side_effect = [
            errors.ServerError(
                503,
                {"error": {"status": "UNAVAILABLE", "message": "High demand"}},
            ),
            SimpleNamespace(text="Fallback response."),
        ]

        reply = _generate_gemini_reply("Test prompt")

        self.assertEqual(reply, "Fallback response.")
        self.assertEqual(
            [
                call.kwargs["model"]
                for call in client.models.generate_content.call_args_list
            ],
            ["gemini-3.8-flash", "gemini-3-flash-preview"],
        )
        client.close.assert_called_once()

    @override_settings(
        GEMINI_API_KEY="test-key",
        GEMINI_MODEL="gemini-3.8-flash",
        GEMINI_FALLBACK_MODEL="gemini-3-flash-preview",
    )
    @patch("google.genai.Client")
    def test_chat_does_not_fallback_for_other_server_errors(self, client_class):
        client = client_class.return_value
        client.models.generate_content.side_effect = errors.ServerError(
            500,
            {"error": {"status": "INTERNAL", "message": "Provider error"}},
        )

        with self.assertRaises(errors.ServerError):
            _generate_gemini_reply("Test prompt")

        client.models.generate_content.assert_called_once()
        client.close.assert_called_once()
