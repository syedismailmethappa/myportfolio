"""Public endpoints for health checks and contact submissions."""

import logging
import smtplib

from django.conf import settings
from django.core.mail import EmailMessage
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from .serializers import ContactSerializer

logger = logging.getLogger(__name__)


class ContactRateThrottle(AnonRateThrottle):
    """Limit anonymous contact posts per IP. This is the basic spam throttle."""

    scope = 'contact'


class HealthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        return Response({'status': 'ok', 'service': 'portfolio-api'})


class ContactView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ContactRateThrottle]

    def post(self, request):
        serializer = ContactSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'ok': False, 'errors': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not all(
            (
                settings.EMAIL_HOST_USER,
                settings.EMAIL_HOST_PASSWORD,
                settings.CONTACT_RECEIVER_EMAIL,
            )
        ):
            logger.error('Contact email settings are incomplete.')
            return Response(
                {
                    'ok': False,
                    'message': 'Email delivery is not configured. Please try again later.',
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        data = serializer.validated_data
        email = EmailMessage(
            subject=f"Portfolio contact: {data['subject']}",
            body=(
                f"Name: {data['name']}\n"
                f"Email: {data['email']}\n"
                f"Subject: {data['subject']}\n\n"
                f"{data['message']}"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.CONTACT_RECEIVER_EMAIL],
            reply_to=[data['email']],
        )
        try:
            if not email.send(fail_silently=False):
                raise smtplib.SMTPException('SMTP backend did not send the message.')
        except (smtplib.SMTPException, OSError):
            logger.exception('Unable to deliver portfolio contact email.')
            return Response(
                {
                    'ok': False,
                    'message': 'We could not deliver your message right now. Please try again later.',
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        serializer.save()
        return Response(
            {'ok': True, 'message': 'Thanks. Your message has been sent.'},
            status=status.HTTP_201_CREATED,
        )
