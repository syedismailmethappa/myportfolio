from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from google_auth_oauthlib.flow import InstalledAppFlow

from apps.contact.email import GMAIL_SEND_SCOPE


class Command(BaseCommand):
    help = 'Authorize Gmail locally and save its refresh token to backend/.env.'

    def handle(self, *args, **options):
        if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
            raise CommandError(
                'Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in backend/.env first.'
            )

        env_path = Path(settings.BASE_DIR) / '.env'
        if not env_path.is_file():
            raise CommandError(
                'backend/.env is missing. Copy backend/.env.example to backend/.env first.'
            )

        client_config = {
            'web': {
                'client_id': settings.GOOGLE_CLIENT_ID,
                'client_secret': settings.GOOGLE_CLIENT_SECRET,
                'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                'token_uri': 'https://oauth2.googleapis.com/token',
                'redirect_uris': ['http://localhost:8765/'],
            }
        }
        flow = InstalledAppFlow.from_client_config(
            client_config,
            scopes=[GMAIL_SEND_SCOPE],
        )
        authorization_options = {
            'host': 'localhost',
            'port': 8765,
            'access_type': 'offline',
            'prompt': 'consent',
        }
        if settings.CONTACT_RECEIVER_EMAIL:
            authorization_options['login_hint'] = settings.CONTACT_RECEIVER_EMAIL

        credentials = flow.run_local_server(**authorization_options)
        if not credentials.refresh_token:
            raise CommandError(
                'Google did not return a refresh token. Revoke this OAuth app '
                'from your Google Account and run the command again.'
            )

        self._save_refresh_token(env_path, credentials.refresh_token)
        self.stdout.write(
            self.style.SUCCESS('Google refresh token saved to backend/.env.')
        )

    @staticmethod
    def _save_refresh_token(env_path: Path, refresh_token: str) -> None:
        if any(character in refresh_token for character in '\r\n'):
            raise CommandError('Google returned an invalid refresh token.')

        lines = env_path.read_text(encoding='utf-8-sig').splitlines()
        key = 'GOOGLE_REFRESH_TOKEN='
        updated_lines = []
        token_written = False

        for line in lines:
            if line.startswith(key):
                if not token_written:
                    updated_lines.append(f'{key}{refresh_token}')
                    token_written = True
            else:
                updated_lines.append(line)

        if not token_written:
            updated_lines.append(f'{key}{refresh_token}')

        env_path.write_text('\n'.join(updated_lines) + '\n', encoding='utf-8')
