from datetime import datetime

from flask_login import UserMixin

from extensions import bcrypt, db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=False, nullable=False)
    email_verified_at = db.Column(db.DateTime)
    verification_email_sent_at = db.Column(db.DateTime)
    phone_number = db.Column(db.String(32))
    phone_verified_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    imports = db.relationship(
        "Import",
        backref="owner",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

    @property
    def is_verified(self):
        return bool(self.is_active and self.email_verified_at)

    def mark_email_verified(self):
        now = datetime.utcnow()
        self.is_active = True
        self.email_verified_at = now
        self.updated_at = now


class Import(db.Model):
    __tablename__ = "imports"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    display_name = db.Column(db.String(255))
    file_extension = db.Column(db.String(10), nullable=False)
    file_size_bytes = db.Column(db.Integer)
    file_path = db.Column(db.String(500))
    total_rows = db.Column(db.Integer)
    valid_rows = db.Column(db.Integer)
    status = db.Column(db.String(20), default="pending")
    error_message = db.Column(db.Text)
    imported_at = db.Column(db.DateTime, default=datetime.utcnow)
    kpi = db.relationship("KpiSnapshot", backref="import_ref", uselist=False, cascade="all, delete-orphan")
    status_agg = db.relationship("AggStatus", backref="import_ref", cascade="all, delete-orphan")
    trend_agg = db.relationship("AggTrend", backref="import_ref", cascade="all, delete-orphan")

    @property
    def label(self):
        return self.display_name or self.original_name


class KpiSnapshot(db.Model):
    __tablename__ = "kpi_snapshots"

    id = db.Column(db.Integer, primary_key=True)
    import_id = db.Column(db.Integer, db.ForeignKey("imports.id"), unique=True)
    chiffre_affaires = db.Column(db.Float)
    total_commandes = db.Column(db.Integer)
    commandes_livrees = db.Column(db.Integer)
    panier_moyen = db.Column(db.Float)
    taux_livraison = db.Column(db.Float)
    date_min = db.Column(db.String(20))
    date_max = db.Column(db.String(20))
    computed_at = db.Column(db.DateTime, default=datetime.utcnow)


class AggStatus(db.Model):
    __tablename__ = "agg_status"

    id = db.Column(db.Integer, primary_key=True)
    import_id = db.Column(db.Integer, db.ForeignKey("imports.id"))
    label = db.Column(db.String(50))
    order_count = db.Column(db.Integer)


class AggTrend(db.Model):
    __tablename__ = "agg_trend"

    id = db.Column(db.Integer, primary_key=True)
    import_id = db.Column(db.Integer, db.ForeignKey("imports.id"))
    day = db.Column(db.String(20))
    revenue = db.Column(db.Float)
