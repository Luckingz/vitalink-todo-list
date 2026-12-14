"""User model — shared by Authentication (Bernard) and Data ownership."""

from datetime import datetime, timezone

from flask_login import UserMixin

from app.extensions import bcrypt, db


class User(UserMixin, db.Model):
    """Registered application user. Passwords are always stored as bcrypt hashes."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    lists = db.relationship(
        "TodoList",
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="select",
    )

    def set_password(self, raw_password: str) -> None:
        """Hash and store a password using bcrypt (never store plaintext)."""
        self.password_hash = bcrypt.generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password: str) -> bool:
        """Verify a candidate password against the stored bcrypt hash."""
        if not self.password_hash:
            return False
        return bcrypt.check_password_hash(self.password_hash, raw_password)

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"
