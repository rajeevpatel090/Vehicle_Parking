import enum
from flask_login import UserMixin
from datetime import datetime
from . import db

# ---------- Enum for Parking Spot Status ----------
class SpotStatus(enum.Enum):
    OCCUPIED = "OCCUPIED"
    AVAILABLE = "AVAILABLE"

# ---------- User Model ----------
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    pincode = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default='user')  # 'admin' or 'user'
    reservations = db.relationship("Reservation", back_populates="user", cascade="all, delete-orphan")

    def is_admin(self):
        return self.role == "admin"

# ---------- Parking Lot Model ----------
class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    location_name = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    pin_code = db.Column(db.String, nullable=False)
    price = db.Column(db.Float, nullable=False)
    max_spots = db.Column(db.Integer, nullable=False)
    spots = db.relationship("ParkingSpot", back_populates="lot", cascade="all, delete-orphan")

# ---------- Parking Spot Model ----------
class ParkingSpot(db.Model):
    __tablename__ = 'parking_spots'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'), nullable=False)
    status = db.Column(db.Enum(SpotStatus), default=SpotStatus.AVAILABLE, nullable=False)
    is_occupied = db.Column(db.Boolean, default=False)
    lot = db.relationship("ParkingLot", back_populates="spots")
    reservations = db.relationship("Reservation", back_populates="spot", cascade="all, delete-orphan")

# ---------- Reservation Model ----------
class Reservation(db.Model):
    __tablename__ = 'reservations'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spots.id'), nullable=False)
    parking_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    leaving_timestamp = db.Column(db.DateTime, nullable=False)
    parking_cost = db.Column(db.Float, nullable=False)
    vehicle_number = db.Column(db.String, nullable=False)
    user = db.relationship("User", back_populates="reservations")
    spot = db.relationship("ParkingSpot", back_populates="reservations")
    status = db.Column(db.String(20), default="active")  # values: active, released


# ---------- Initialize Database (Optional utility) ----------
def init_db(app):
    db.init_app(app)
