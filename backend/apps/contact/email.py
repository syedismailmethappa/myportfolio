import base64
from email.message import EmailMessage
from email.policy import SMTP

from django.conf import settings
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from httplib2 import HttpLib2Error

GMAIL_SEND_SCOPE = 'https://www.googleapis.com/auth/gmail.send'


class EmailDeliveryError(Exception):
    pass


def send_contact_email(data: dict[str, str]) -> None:
    try:
        message = EmailMessage(policy=SMTP)
        message['To'] = settings.CONTACT_RECEIVER_EMAIL
        message['From'] = settings.CONTACT_RECEIVER_EMAIL
        message['Subject'] = f"Portfolio contact: {data['subject']}"
        message['Reply-To'] = data['email']
        message.set_content(
            (
                f"Name: {data['name']}\n"
                f"Email: {data['email']}\n"
                f"Subject: {data['subject']}\n\n"
                f"{data['message']}"
            )
        )
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('ascii')

        credentials = Credentials(
            token=None,
            refresh_token=settings.GOOGLE_REFRESH_TOKEN,
            token_uri='https://oauth2.googleapis.com/token',
            client_id=settings.GOOGLE_CLIENT_ID,
            client_secret=settings.GOOGLE_CLIENT_SECRET,
            scopes=[GMAIL_SEND_SCOPE],
        )
        credentials.refresh(GoogleAuthRequest())
        service = build(
            'gmail',
            'v1',
            credentials=credentials,
            cache_discovery=False,
        )
        result = (
            service.users()
            .messages()
            .send(userId='me', body={'raw': raw_message})
            .execute()
        )
    except (GoogleAuthError, HttpError, HttpLib2Error, OSError, ValueError) as error:
        raise EmailDeliveryError(
            f'Gmail API delivery failed ({type(error).__name__}).'
        ) from error

    if not isinstance(result, dict) or not result.get('id'):
        raise EmailDeliveryError('Gmail API did not confirm the message.')
