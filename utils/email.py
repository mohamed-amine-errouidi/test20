import logging
from datetime import datetime

from flask import current_app, render_template, url_for
from flask_mail import Message

from extensions import mail
from utils.tokens import generate_email_verification_token

logger = logging.getLogger(__name__)


def send_verification_email(user):
    token = generate_email_verification_token(user)
    verification_url = f"{current_app.config['APP_BASE_URL']}{url_for('auth.verify_email', token=token)}"
    html = render_template(
        "emails/verify_email.html",
        app_name=current_app.config["APP_NAME"],
        user=user,
        verification_url=verification_url,
        expires_minutes=current_app.config["TOKEN_MAX_AGE_SECONDS"] // 60,
    )

    subject = f"Verify your {current_app.config['APP_NAME']} account"
    sender = current_app.config.get("MAIL_DEFAULT_SENDER")
    if not sender or not current_app.config.get("MAIL_USERNAME"):
        logger.warning("Email credentials are not configured. Verification link: %s", verification_url)
        return False

    msg = Message(subject=subject, sender=sender, recipients=[user.email], html=html)
    mail.send(msg)
    user.verification_email_sent_at = datetime.utcnow()
    return True
