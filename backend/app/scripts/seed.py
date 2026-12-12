"""Seed initial demo accounts (admin, driver01), vehicle, and Edge camera device."""
from datetime import date
import os

from dotenv import load_dotenv

load_dotenv()

from backend.app.core.database import Base, SessionLocal, engine
from backend.app.core.security import hash_device_key, hash_password
from backend.app.models.fleet import CameraDevice, Vehicle
from backend.app.models.user import Driver, User


def run_seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin is None:
            admin = User(
                username="admin",
                password_hash=hash_password("Admin@123"),
                full_name="Quản trị Đội xe SleepAlert",
                role="ADMIN",
                is_active=True,
                token_version=1,
            )
            db.add(admin)
            db.flush()

        driver_user = db.query(User).filter(User.username == "driver01").first()
        if driver_user is None:
            driver_user = User(
                username="driver01",
                password_hash=hash_password("Driver@123"),
                full_name="Nguyễn Văn An",
                role="DRIVER",
                is_active=True,
                token_version=1,
            )
            db.add(driver_user)
            db.flush()

            driver = Driver(
                user_id=driver_user.id,
                cccd_number="079200012345",
                date_of_birth=date(1995, 5, 15),
                gender="Nam",
                address="Quận 1, TP Hồ Chí Minh",
                phone="0901234567",
                license_number="FC-79012345",
            )
            db.add(driver)
            db.flush()
        else:
            driver = db.query(Driver).filter(Driver.user_id == driver_user.id).first()

        vehicle = db.query(Vehicle).filter(Vehicle.license_plate == "43A-9999").first()
        if vehicle is None:
            vehicle = Vehicle(
                license_plate="43A-9999",
                model="Hyundai HD320 15T",
                vehicle_type="TRUCK",
                status="ACTIVE",
                default_driver_id=driver.id if driver else None,
            )
            db.add(vehicle)
            db.flush()

        raw_device_key = os.getenv("EDGE_DEVICE_KEY", "sa_dev_demo_key_cam01")
        device = db.query(CameraDevice).filter(CameraDevice.device_code == "CAM-01").first()
        if device is None:
            device = CameraDevice(
                device_code="CAM-01",
                device_key_hash=hash_device_key(raw_device_key),
                vehicle_id=vehicle.id,
            )
            db.add(device)

        db.commit()
        print("Seed completed: admin (Admin@123), driver01 (Driver@123), vehicle 43A-9999, device CAM-01.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
