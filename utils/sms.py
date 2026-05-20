import logging

from flask import current_app

logger = logging.getLogger(__name__)


def send_sms_otp(phone_number):
    """Optional Twilio Verify integration hook.

    Install twilio and set SMS_PROVIDER=twilio plus TWILIO_* env vars to enable.
    """
    if current_app.config.get("SMS_PROVIDER") != "twilio":
        logger.info("SMS OTP provider disabled; skipping OTP for %s", phone_number)
        return False

    from twilio.rest import Client

    client = Client(current_app.config["TWILIO_ACCOUNT_SID"], current_app.config["TWILIO_AUTH_TOKEN"])
    client.verify.v2.services(current_app.config["TWILIO_VERIFY_SERVICE_SID"]).verifications.create(
        to=phone_number,
        channel="sms",
    )
    return True


def check_sms_otp(phone_number, code):
    if current_app.config.get("SMS_PROVIDER") != "twilio":
        return False

    from twilio.rest import Client

    client = Client(current_app.config["TWILIO_ACCOUNT_SID"], current_app.config["TWILIO_AUTH_TOKEN"])
    result = client.verify.v2.services(current_app.config["TWILIO_VERIFY_SERVICE_SID"]).verification_checks.create(
        to=phone_number,
        code=code,
    )
    return result.status == "approved"
