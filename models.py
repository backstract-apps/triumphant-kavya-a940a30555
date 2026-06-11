from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AdminAuditLogs(Base):
    __tablename__ = "admin_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_user_id = Column(Integer)
    action = Column(String)
    target_table = Column(String, nullable=True)
    target_record_id = Column(Integer, nullable=True)
    payload = Column(String, nullable=True)
    performed_at_dt = Column(DateTime, server_default=text_sql("now()"))


class DriverLocations(Base):
    __tablename__ = "driver_locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    latitude = Column(Float)
    longitude = Column(Float)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Earnings(Base):
    __tablename__ = "earnings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    ride_id = Column(Integer)
    gross_amount = Column(Float)
    platform_fee = Column(Float)
    net_amount = Column(Float)
    payout_status = Column(String)
    earned_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    ride_id = Column(Integer, nullable=True)
    message = Column(String)
    type = Column(String)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OtpVerifications(Base):
    __tablename__ = "otp_verifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    phone = Column(String)
    otp_code = Column(String)
    is_used = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    base_amount = Column(Float)
    surge_amount = Column(Float)
    tax_amount = Column(Float)
    amount = Column(Float)
    method = Column(String)
    status = Column(String)
    transaction_ref = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone = Column(String)
    vehicle_details = Column(String, nullable=True)
    is_online = Column(Integer)
    profile_photo_url = Column(String, nullable=True)
    rating = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RideRatings(Base):
    __tablename__ = "ride_ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    rated_by_user_id = Column(Integer)
    rated_profile_id = Column(Integer)
    score = Column(Float)
    comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Rides(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    driver_id = Column(Integer, nullable=True)
    status = Column(String)
    ride_category = Column(String)
    pickup_address = Column(String)
    pickup_latitude = Column(Float)
    pickup_longitude = Column(Float)
    drop_address = Column(String)
    drop_latitude = Column(Float)
    drop_longitude = Column(Float)
    fare_estimate = Column(Float, nullable=True)
    surge_multiplier = Column(Float)
    otp = Column(String, nullable=True)
    distance_km = Column(Float, nullable=True)
    start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedAddresses(Base):
    __tablename__ = "saved_addresses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    label = Column(String)
    address_text = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SurgeZones(Base):
    __tablename__ = "surge_zones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    zone_name = Column(String)
    center_latitude = Column(Float)
    center_longitude = Column(Float)
    radius_km = Column(Float)
    multiplier = Column(Float)
    multiplier_cap = Column(Float)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


