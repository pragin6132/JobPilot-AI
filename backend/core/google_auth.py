"""
Google OAuth id_token verification.

The frontend obtains a Google id_token via Google Identity Services (client-side
sign-in). This module verifies that token's signature and audience against
Google's public keys before we trust any claims in it — never decode a Google
token without verifying it first.
"""
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from config.settings import get_settings
from core.exceptions import UnauthorizedException

settings = get_settings()
_google_request = google_requests.Request()


def verify_google_id_token(token: str) -> dict:
    """Returns the verified token claims (email, name, picture, ...) or raises UnauthorizedException."""
    if not settings.GOOGLE_CLIENT_ID:
        raise UnauthorizedException("Google login is not configured on this server.")

    try:
        claims = google_id_token.verify_oauth2_token(token, _google_request, settings.GOOGLE_CLIENT_ID)
    except ValueError as exc:
        raise UnauthorizedException("Invalid Google credential.") from exc

    if not claims.get("email_verified", False):
        raise UnauthorizedException("Google account email is not verified.")

    return claims
