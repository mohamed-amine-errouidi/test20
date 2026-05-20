from flask import current_app
from itsdangerous import URLSafeTimedSerializer


EMAIL_VERIFICATION_SALT = "email-verification"


def _serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"])


def generate_email_verification_token(user):
    return _serializer().dumps(
        {"user_id": user.id, "email": user.email},
        salt=current_app.config.get("SECURITY_PASSWORD_SALT", EMAIL_VERIFICATION_SALT),
    )


def verify_email_verification_token(token, max_age=None):
    if max_age is None:
        max_age = current_app.config["TOKEN_MAX_AGE_SECONDS"]
    return _serializer().loads(
        token,
        salt=current_app.config.get("SECURITY_PASSWORD_SALT", EMAIL_VERIFICATION_SALT),
        max_age=max_age,
    )
