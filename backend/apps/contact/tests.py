import base64
from email.parser import BytesParser
from email.policy import default
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase
from django.test import override_settings
from google.auth.exceptions import RefreshError
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.errors import HttpError
from httplib2 import Response
from rest_framework.test import APIClient

from apps.contact.management.commands.generate_gmail_refresh_token import Command

from .email import EmailDeliveryError, send_contact_email
from .models import ContactMessage

TEST_GOOGLE_SETTINGS = {
    'GOOGLE_CLIENT_ID': 'test-client-id',
    'GOOGLE_CLIENT_SECRET': 'test-client-secret',
    'GOOGLE_REFRESH_TOKEN': 'test-refresh-token',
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
        with override_settings(**TEST_GOOGLE_SETTINGS):
            with (
                patch('apps.contact.email.Credentials.refresh'),
                patch('apps.contact.email.GoogleAuthRequest'),
                patch('apps.contact.email.build') as build,
            ):
                send_request = (
                    build.return_value.users.return_value.messages.return_value.send
                )
                send_request.return_value.execute.return_value = {
                    'id': 'gmail-message-id'
                }
                response = self.client.post('/api/contact/', self.payload, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()['ok'])
        saved = ContactMessage.objects.get()
        self.assertEqual(saved.email, 'test@example.com')
        self.assertEqual(saved.name, 'Test User')
        build.assert_called_once()
        send_request.assert_called_once()

    def test_email_not_configured_returns_service_unavailable(self):
        with override_settings(
            GOOGLE_CLIENT_ID='',
            GOOGLE_CLIENT_SECRET='',
            GOOGLE_REFRESH_TOKEN='',
            CONTACT_RECEIVER_EMAIL='',
        ):
            response = self.client.post('/api/contact/', self.payload, format='json')

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()['ok'])
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_email_failure_returns_safe_error(self):
        with override_settings(**TEST_GOOGLE_SETTINGS):
            with patch(
                'apps.contact.views.send_contact_email',
                side_effect=EmailDeliveryError('Gmail API delivery failed.'),
            ):
                response = self.client.post('/api/contact/', self.payload, format='json')

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.json()['ok'])
        self.assertNotIn('test-client-secret', response.json()['message'])
        self.assertNotIn('test-refresh-token', response.json()['message'])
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

    def test_subject_header_injection_is_rejected(self):
        payload = {
            **self.payload,
            'subject': 'Hello\r\nBcc: attacker@example.com',
        }
        response = self.client.post('/api/contact/', payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_email_header_injection_is_rejected(self):
        payload = {
            **self.payload,
            'email': 'test@example.com\r\nBcc: attacker@example.com',
        }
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


class GmailApiEmailTests(SimpleTestCase):
    @override_settings(**TEST_GOOGLE_SETTINGS)
    def test_sends_expected_message_through_gmail_api(self):
        with (
            patch('apps.contact.email.Credentials.refresh') as refresh,
            patch('apps.contact.email.GoogleAuthRequest') as auth_request,
            patch('apps.contact.email.build') as build,
        ):
            send_request = (
                build.return_value.users.return_value.messages.return_value.send
            )
            send_request.return_value.execute.return_value = {'id': 'gmail-message-id'}

            send_contact_email(
                {
                    'name': 'Test User',
                    'email': 'test@example.com',
                    'subject': 'Hello there',
                    'message': 'I would like to talk about a project.',
                }
            )

        credentials = build.call_args.kwargs['credentials']
        self.assertEqual(credentials.client_id, 'test-client-id')
        self.assertEqual(credentials.client_secret, 'test-client-secret')
        self.assertEqual(credentials.refresh_token, 'test-refresh-token')
        self.assertIn('https://www.googleapis.com/auth/gmail.send', credentials.scopes)
        refresh.assert_called_once()
        refresh.assert_called_once_with(auth_request.return_value)
        build.assert_called_once_with(
            'gmail',
            'v1',
            credentials=credentials,
            cache_discovery=False,
        )

        raw_message = send_request.call_args.kwargs['body']['raw']
        message = BytesParser(policy=default).parsebytes(
            base64.urlsafe_b64decode(raw_message)
        )
        self.assertEqual(send_request.call_args.kwargs['userId'], 'me')
        self.assertEqual(message['from'], 'receiver@example.com')
        self.assertEqual(message['to'], 'receiver@example.com')
        self.assertEqual(message['subject'], 'Portfolio contact: Hello there')
        self.assertEqual(message['reply-to'], 'test@example.com')
        self.assertEqual(
            message.get_content().replace('\r\n', '\n'),
            'Name: Test User\n'
            'Email: test@example.com\n'
            'Subject: Hello there\n\n'
            'I would like to talk about a project.\n',
        )

    @override_settings(**TEST_GOOGLE_SETTINGS)
    def test_oauth_refresh_failure_raises_safe_delivery_error(self):
        with (
            patch(
                'apps.contact.email.Credentials.refresh',
                side_effect=RefreshError('test-refresh-token'),
            ),
            patch('apps.contact.email.GoogleAuthRequest'),
        ):
            with self.assertRaises(EmailDeliveryError) as error:
                send_contact_email(
                    {
                        'name': 'Test User',
                        'email': 'test@example.com',
                        'subject': 'Hello there',
                        'message': 'I would like to talk about a project.',
                    }
                )

        self.assertNotIn('test-refresh-token', str(error.exception))

    @override_settings(**TEST_GOOGLE_SETTINGS)
    def test_gmail_api_failure_raises_safe_delivery_error(self):
        http_error = HttpError(Response({'status': 403}), b'forbidden')
        with (
            patch('apps.contact.email.Credentials.refresh'),
            patch('apps.contact.email.GoogleAuthRequest'),
            patch('apps.contact.email.build') as build,
        ):
            execute = (
                build.return_value.users.return_value.messages.return_value.send
                .return_value.execute
            )
            execute.side_effect = http_error

            with self.assertRaises(EmailDeliveryError) as error:
                send_contact_email(
                    {
                        'name': 'Test User',
                        'email': 'test@example.com',
                        'subject': 'Hello there',
                        'message': 'I would like to talk about a project.',
                    }
                )

        self.assertNotIn('forbidden', str(error.exception))


class GmailOAuthSetupTests(SimpleTestCase):
    def test_oauth_command_saves_token_without_printing_it(self):
        refresh_token = 'private-refresh-token'
        with TemporaryDirectory() as directory:
            env_path = Path(directory) / '.env'
            env_path.write_text(
                'GOOGLE_CLIENT_ID=test-client-id\n'
                'GOOGLE_CLIENT_SECRET=test-client-secret\n',
                encoding='utf-8',
            )
            run_local_server = Mock(
                return_value=SimpleNamespace(refresh_token=refresh_token)
            )
            flow = SimpleNamespace(run_local_server=run_local_server)
            output = StringIO()

            with (
                override_settings(
                    BASE_DIR=Path(directory),
                    GOOGLE_CLIENT_ID='test-client-id',
                    GOOGLE_CLIENT_SECRET='test-client-secret',
                    CONTACT_RECEIVER_EMAIL='sender@example.com',
                ),
                patch.object(
                    InstalledAppFlow,
                    'from_client_config',
                    return_value=flow,
                ) as from_client_config,
            ):
                call_command('generate_gmail_refresh_token', stdout=output)

            saved_env = env_path.read_text(encoding='utf-8')

        self.assertIn(f'GOOGLE_REFRESH_TOKEN={refresh_token}', saved_env)
        self.assertIn('GOOGLE_CLIENT_SECRET=test-client-secret', saved_env)
        self.assertNotIn(refresh_token, output.getvalue())
        from_client_config.assert_called_once()
        self.assertEqual(
            from_client_config.call_args.kwargs['scopes'],
            ['https://www.googleapis.com/auth/gmail.send'],
        )
        run_local_server.assert_called_once_with(
            host='localhost',
            port=8765,
            access_type='offline',
            prompt='consent',
            login_hint='sender@example.com',
        )

    @override_settings(GOOGLE_CLIENT_ID='', GOOGLE_CLIENT_SECRET='')
    def test_oauth_command_requires_client_credentials(self):
        with self.assertRaises(CommandError):
            Command().handle()
