
import secrets
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext
from database.db import get_connection


password_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password):
    return password_context.hash(password)


def verify_password(password, password_hash):
    return password_context.verify(password, password_hash)


def generate_otp():
    return f"{secrets.randbelow(1000000):06d}"


def register_user(full_name, email, password):

    connection = get_connection()

    try:

        normalized_email = email.lower().strip()

        # Check whether this email already exists.
        existing_user = connection.execute(
            """
            SELECT id, is_verified
            FROM users
            WHERE email = ?
            """,
            (normalized_email,)
        ).fetchone()

        # Existing verified account.
        if existing_user and existing_user["is_verified"]:

            return {
                "success": False,
                "message": "Email already registered."
            }

        # Generate a fresh OTP.
        otp = generate_otp()
        otp_hash = hash_password(otp)

        expires_at = (
            datetime.now(timezone.utc) + timedelta(minutes=5)
        ).isoformat()

        # Existing account that has not completed verification.
        if existing_user:

            user_id = existing_user["id"]

            connection.execute(
                """
                INSERT INTO otp_challenges (
                    user_id,
                    otp_hash,
                    expires_at,
                    attempts
                )
                VALUES (?, ?, ?, 0)

                ON CONFLICT(user_id)
                DO UPDATE SET
                    otp_hash = excluded.otp_hash,
                    expires_at = excluded.expires_at,
                    attempts = 0
                """,
                (user_id, otp_hash, expires_at)
            )

            connection.commit()

            return {
                "success": True,
                "message": "Your account is awaiting verification. A new OTP has been sent to your email.",
                "user_id": user_id,
                "otp": otp,
                "is_new_user": False
            }

        # New account.
        password_hash = hash_password(password)

        cursor = connection.execute(
            """
            INSERT INTO users (
                full_name,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
            """,
            (
                full_name.strip(),
                normalized_email,
                password_hash
            )
        )

        user_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO otp_challenges (
                user_id,
                otp_hash,
                expires_at,
                attempts
            )
            VALUES (?, ?, ?, 0)
            """,
            (user_id, otp_hash, expires_at)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Registration started. OTP verification is required.",
            "user_id": user_id,
            "otp": otp,
            "is_new_user": True
        }

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def verify_otp(user_id, entered_otp):

    connection = get_connection()

    try:

        challenge = connection.execute(
            """
            SELECT * FROM otp_challenges
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

        if challenge is None:

            return {
                "success": False,
                "message": "OTP not found. Please register again."
            }

        if challenge["attempts"] >= 5:

            return {
                "success": False,
                "message": "Maximum OTP attempts reached."
            }

        expires_at = datetime.fromisoformat(
            challenge["expires_at"]
        )

        if datetime.now(timezone.utc) >= expires_at:

            connection.execute(
                "DELETE FROM otp_challenges WHERE user_id = ?",
                (user_id,)
            )

            connection.commit()

            return {
                "success": False,
                "message": "OTP expired. Please register again to receive a new OTP."
            }

        if not password_context.verify(
            entered_otp,
            challenge["otp_hash"]
        ):

            connection.execute(
                """
                UPDATE otp_challenges
                SET attempts = attempts + 1
                WHERE user_id = ?
                """,
                (user_id,)
            )

            connection.commit()

            return {
                "success": False,
                "message": "Incorrect OTP."
            }

        connection.execute(
            """
            UPDATE users
            SET is_verified = 1
            WHERE id = ?
            """,
            (user_id,)
        )

        connection.execute(
            "DELETE FROM otp_challenges WHERE user_id = ?",
            (user_id,)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Email verification successful!"
        }

    finally:

        connection.close()
