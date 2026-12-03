import getpass

from app.database.connection import SessionLocal
from app.models import Doctor, DoctorCredentials
from app.security.password import hash_password


def reset_password():
    db = SessionLocal()

    try:
        doctor_id = int(input("Enter Doctor ID: "))

        doctor = db.query(Doctor).filter(
            Doctor.id == doctor_id
        ).first()

        if not doctor:
            print("ERROR: Doctor not found.")
            return

        credentials = db.query(DoctorCredentials).filter(
            DoctorCredentials.doctor_id == doctor_id
        ).first()

        if not credentials:
            print("ERROR: Doctor credentials not found.")
            return

        password = getpass.getpass("Enter NEW password: ")
        confirm = getpass.getpass("Confirm NEW password: ")

        if password != confirm:
            print("ERROR: Passwords do not match.")
            return

        try:
            new_hash = hash_password(password)
        except ValueError as exc:
            print("ERROR:", exc)
            return

        credentials.password_hash = new_hash
        credentials.is_active = True

        db.commit()

        print("\nSUCCESS: Doctor password updated.")
        print("Doctor ID:", doctor.id)
        print("Doctor Code:", doctor.doctor_code)

    except ValueError:
        db.rollback()
        print("ERROR: Invalid Doctor ID.")

    except Exception as exc:
        db.rollback()
        print("ERROR:", str(exc))

    finally:
        db.close()


if __name__ == "__main__":
    reset_password()