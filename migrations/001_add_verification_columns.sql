-- Run only if upgrading an existing database created before email verification.
-- For fresh databases, SQLAlchemy creates these columns from models.py.

ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE users ADD COLUMN email_verified_at TIMESTAMP NULL;
ALTER TABLE users ADD COLUMN verification_email_sent_at TIMESTAMP NULL;
ALTER TABLE users ADD COLUMN phone_number VARCHAR(32) NULL;
ALTER TABLE users ADD COLUMN phone_verified_at TIMESTAMP NULL;
ALTER TABLE users ADD COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);
CREATE INDEX IF NOT EXISTS ix_users_username ON users (username);
