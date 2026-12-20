import smtplib
from unittest.mock import patch

from django.core import mail
from django.test import TestCase
from django.test import override_settings
from rest_framework.test import APIClient

from .models import ContactMessage

TEST_EMAIL_SETTINGS = {
    'EMAIL_BACKEND': 'django.core.mail.backends.locmem.EmailBackend',
    'EMAIL_HOST_USER': 'sender@example.com',
    'EMAIL_HOST_PASSWORD': 'test-only-password',
    'DEFAULT_FROM_EMAIL': 'sender@example.com',
    'CONTACT_RECEIVER_EMAIL': 'receiver@example.com',
}


class ContactApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.payload = {
            'name': 'Test User',
            'email': 'Test@Example.com',
            'subject': 'Hello there',
            'message': 'I would like to talk about a project.',
        }

    def test_health(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')

    def test_contact_saves_message(self):
        with override_settings(**TEST_EMAIL_SETTINGS):
            response = self.client.post('/api/contact/', self.payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()['ok'])
        saved = ContactMessage.objects.get()
        self.assertEqual(saved.email, 'test@example.com')
        self.assertEqual(saved.name, 'Test User')
        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.to, ['receiver@example.com'])
        self.assertEqual(sent.reply_to, ['test@example.com'])
        self.assertIn('Test User', sent.body)
        self.assertIn('I would like to talk about a project.', sent.body)

    def test_email_not_configured_returns_service_unavailable(self):
        response = self.client.post('/api/contact/', self.payload, format='json')
        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()['ok'])
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_smtp_failure_returns_safe_error(self):
        with override_settings(**TEST_EMAIL_SETTINGS):
            with patch(
                'apps.contact.views.EmailMessage.send',
                side_effect=smtplib.SMTPAuthenticationError(535, b'Authentication failed'),
            ):
                response = self.client.post('/api/contact/', self.payload, format='json')

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()['ok'])
        self.assertNotIn('Authentication failed', response.json()['message'])
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_empty_submission_is_rejected(self):
        response = self.client.post('/api/contact/', {}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertIn('name', response.json()['errors'])

    def test_invalid_email_is_rejected(self):
        payload = {**self.payload, 'email': 'not-an-email'}
        response = self.client.post('/api/contact/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_short_message_is_rejected(self):
        payload = {**self.payload, 'message': 'too short'}
        response = self.client.post('/api/contact/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_is_rejected(self):
        payload = {**self.payload, 'hp_field': 'https://spam.example'}
        response = self.client.post('/api/contact/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_get_contact_is_not_allowed(self):
        response = self.client.get('/api/contact/')
        self.assertEqual(response.status_code, 405)

    def test_local_frontend_cors_preflight_is_allowed(self):
        response = self.client.options(
            '/api/contact/',
            HTTP_ORIGIN='http://127.0.0.1:5173',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='POST',
        )
        self.assertEqual(response['Access-Control-Allow-Origin'], 'http://127.0.0.1:5173')
