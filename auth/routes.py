import re
from datetime import datetime, timedelta

from flask import Blueprint, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from itsdangerous import BadSignature, SignatureExpired
from sqlalchemy import or_

from extensions import db, limiter
from models import User
from utils.email import send_verification_email
from utils.sms import check_sms_otp, send_sms_otp
from utils.tokens import verify_email_verification_token

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _json_error(message, status):
    return jsonify({"error": message}), status


def _password_is_strong(password):
    return (
        len(password) >= 10
        and re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
    )


@auth_bp.get("/login")
def login_page():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    return render_template("auth.html", mode="login")


@auth_bp.get("/register")
def register_page():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    return render_template("auth.html", mode="register")


@auth_bp.post("/api/login")
@limiter.limit("10 per minute; 40 per hour")
def api_login():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return _json_error("Email ou mot de passe incorrect.", 401)
    if not user.is_verified:
        return _json_error("Veuillez vérifier votre email avant de vous connecter.", 403)

    login_user(user, remember=True)
    return jsonify({"ok": True, "username": user.username})


@auth_bp.post("/api/register")
@limiter.limit("5 per minute; 20 per hour")
def api_register():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not email or not username or not password:
        return _json_error("Tous les champs sont requis.", 400)
    if not EMAIL_RE.match(email):
        return _json_error("Adresse email invalide.", 400)
    if not re.match(r"^[A-Za-z0-9_.-]{3,40}$", username):
        return _json_error("Nom d'utilisateur invalide.", 400)
    if not _password_is_strong(password):
        return _json_error("Utilisez au moins 10 caractères avec majuscule, minuscule et chiffre.", 400)
    if User.query.filter(or_(User.email == email, User.username == username)).first():
        return _json_error("Un compte existe déjà avec cet email ou ce nom d'utilisateur.", 409)

    user = User(email=email, username=username, is_active=False)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()
    sent = send_verification_email(user)
    db.session.commit()

    message = "Compte créé. Vérifiez votre email pour l'activer."
    if not sent:
        message += " En développement, consultez les logs serveur pour le lien."
    return jsonify({"ok": True, "message": message}), 201


@auth_bp.get("/verify-email/<token>")
@limiter.limit("20 per hour")
def verify_email(token):
    try:
        data = verify_email_verification_token(token)
    except SignatureExpired:
        return render_template("verification_status.html", status="expired"), 400
    except BadSignature:
        return render_template("verification_status.html", status="invalid"), 400

    user = db.session.get(User, data.get("user_id"))
    if not user or user.email != data.get("email"):
        return render_template("verification_status.html", status="invalid"), 400
    if not user.is_verified:
        user.mark_email_verified()
        db.session.commit()

    return render_template("verification_status.html", status="success")


@auth_bp.post("/api/resend-verification")
@limiter.limit("3 per minute; 10 per hour")
def resend_verification():
    data = request.get_json() or {}
    email = data.get("email", "").strip().lower()
    user = User.query.filter_by(email=email).first()

    generic = {"ok": True, "message": "Si ce compte existe et n'est pas vérifié, un email a été envoyé."}
    if not user or user.is_verified:
        return jsonify(generic)
    if user.verification_email_sent_at and user.verification_email_sent_at > datetime.utcnow() - timedelta(minutes=2):
        return _json_error("Veuillez attendre 2 minutes avant de renvoyer l'email.", 429)

    send_verification_email(user)
    db.session.commit()
    return jsonify(generic)


@auth_bp.post("/api/sms/start")
@limiter.limit("5 per hour")
def sms_start():
    data = request.get_json() or {}
    phone_number = data.get("phone_number", "").strip()
    if not re.match(r"^\+[1-9]\d{7,14}$", phone_number):
        return _json_error("Numéro de téléphone invalide. Utilisez le format E.164, ex: +212600000000.", 400)
    sent = send_sms_otp(phone_number)
    return jsonify({"ok": sent, "message": "OTP envoyé." if sent else "SMS OTP désactivé."})


@auth_bp.post("/api/sms/check")
@limiter.limit("10 per hour")
def sms_check():
    data = request.get_json() or {}
    phone_number = data.get("phone_number", "").strip()
    code = data.get("code", "").strip()
    if not phone_number or not code:
        return _json_error("Numéro et code requis.", 400)
    return jsonify({"ok": check_sms_otp(phone_number, code)})


@auth_bp.get("/logout")
def logout():
    logout_user()
    return redirect(url_for("auth.login_page"))
