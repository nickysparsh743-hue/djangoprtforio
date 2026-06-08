import os
import requests
from django.conf import settings


def send_resend_email(to, subject, html, text=None, from_email=None):
    """Send an email using Resend API.

    Expects the environment variable `RESEND_API_KEY` to be set by the deployer.
    """
    api_key = os.environ.get('RESEND_API_KEY') or getattr(settings, 'RESEND_API_KEY', None)
    if not api_key:
        raise RuntimeError('RESEND_API_KEY not configured in environment')

    if from_email is None:
        from_email = getattr(settings, 'RESEND_FROM_EMAIL', 'Nicholus Mush <nicholusmush@gmail.com>')

    payload = {
        'from': from_email,
        'to': [to] if isinstance(to, str) else list(to),
        'subject': subject,
        'html': html,
    }
    if text:
        payload['text'] = text

    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }

    resp = requests.post('https://api.resend.com/v1/messages', json=payload, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.json()
