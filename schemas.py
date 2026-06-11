from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminAuditLogs(BaseModel):
    admin_user_id: int
    action: str
    target_table: Optional[str]=None
    target_record_id: Optional[Union[int, float]]=None
    payload: Optional[str]=None
    performed_at_dt: Any


class ReadAdminAuditLogs(BaseModel):
    admin_user_id: int
    action: str
    target_table: Optional[str]=None
    target_record_id: Optional[Union[int, float]]=None
    payload: Optional[str]=None
    performed_at_dt: Any
    class Config:
        from_attributes = True


class DriverLocations(BaseModel):
    driver_id: int
    latitude: float
    longitude: float
    recorded_at_dt: Any


class ReadDriverLocations(BaseModel):
    driver_id: int
    latitude: float
    longitude: float
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class Earnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_amount: float
    platform_fee: float
    net_amount: float
    payout_status: str
    earned_at_dt: Any


class ReadEarnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_amount: float
    platform_fee: float
    net_amount: float
    payout_status: str
    earned_at_dt: Any
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    ride_id: Optional[Union[int, float]]=None
    message: str
    type: str
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    ride_id: Optional[Union[int, float]]=None
    message: str
    type: str
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OtpVerifications(BaseModel):
    user_id: int
    phone: str
    otp_code: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadOtpVerifications(BaseModel):
    user_id: int
    phone: str
    otp_code: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    ride_id: int
    base_amount: float
    surge_amount: float
    tax_amount: float
    amount: float
    method: str
    status: str
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    ride_id: int
    base_amount: float
    surge_amount: float
    tax_amount: float
    amount: float
    method: str
    status: str
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: str
    phone: str
    vehicle_details: Optional[str]=None
    is_online: int
    profile_photo_url: Optional[str]=None
    rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: str
    phone: str
    vehicle_details: Optional[str]=None
    is_online: int
    profile_photo_url: Optional[str]=None
    rating: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RideRatings(BaseModel):
    ride_id: int
    rated_by_user_id: int
    rated_profile_id: int
    score: float
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadRideRatings(BaseModel):
    ride_id: int
    rated_by_user_id: int
    rated_profile_id: int
    score: float
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Rides(BaseModel):
    user_id: int
    driver_id: Optional[Union[int, float]]=None
    status: str
    ride_category: str
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    drop_address: str
    drop_latitude: float
    drop_longitude: float
    fare_estimate: Optional[float]=None
    surge_multiplier: float
    otp: Optional[str]=None
    distance_km: Optional[float]=None
    start_dt: Optional[Any]=None
    end_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRides(BaseModel):
    user_id: int
    driver_id: Optional[Union[int, float]]=None
    status: str
    ride_category: str
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    drop_address: str
    drop_latitude: float
    drop_longitude: float
    fare_estimate: Optional[float]=None
    surge_multiplier: float
    otp: Optional[str]=None
    distance_km: Optional[float]=None
    start_dt: Optional[Any]=None
    end_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedAddresses(BaseModel):
    user_id: int
    label: str
    address_text: str
    latitude: float
    longitude: float
    created_at_dt: Optional[Any]=None


class ReadSavedAddresses(BaseModel):
    user_id: int
    label: str
    address_text: str
    latitude: float
    longitude: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SurgeZones(BaseModel):
    zone_name: str
    center_latitude: float
    center_longitude: float
    radius_km: float
    multiplier: float
    multiplier_cap: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSurgeZones(BaseModel):
    zone_name: str
    center_latitude: float
    center_longitude: float
    radius_km: float
    multiplier: float
    multiplier_cap: float
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRideRatings(BaseModel):
    ride_id: Union[int, float] = Field(...)
    rated_by_user_id: Union[int, float] = Field(...)
    rated_profile_id: Union[int, float] = Field(...)
    score: Any = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRideRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    rated_by_user_id: Union[int, float] = Field(...)
    rated_profile_id: Union[int, float] = Field(...)
    score: Any = Field(...)
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOtpVerifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    phone: str = Field(..., max_length=20)
    otp_code: str = Field(..., max_length=6)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOtpVerificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    phone: str = Field(..., max_length=20)
    otp_code: str = Field(..., max_length=6)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminAuditLogs(BaseModel):
    admin_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    target_table: Optional[str]=None
    target_record_id: Optional[Union[int, float]]=None
    payload: Optional[str]=None
    performed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAdminAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    action: str = Field(..., max_length=100)
    target_table: Optional[str]=None
    target_record_id: Optional[Union[int, float]]=None
    payload: Optional[str]=None
    performed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSurgeZones(BaseModel):
    zone_name: str = Field(..., max_length=100)
    center_latitude: Any = Field(...)
    center_longitude: Any = Field(...)
    radius_km: Any = Field(...)
    multiplier: Any = Field(...)
    multiplier_cap: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSurgeZonesId(BaseModel):
    id: str = Field(..., max_length=100)
    zone_name: str = Field(..., max_length=100)
    center_latitude: Any = Field(...)
    center_longitude: Any = Field(...)
    radius_km: Any = Field(...)
    multiplier: Any = Field(...)
    multiplier_cap: Any = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    type: str = Field(..., max_length=30)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    type: str = Field(..., max_length=30)
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    ride_id: Union[int, float] = Field(...)
    base_amount: Any = Field(...)
    surge_amount: Any = Field(...)
    tax_amount: Any = Field(...)
    amount: Any = Field(...)
    method: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    base_amount: Any = Field(...)
    surge_amount: Any = Field(...)
    tax_amount: Any = Field(...)
    amount: Any = Field(...)
    method: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDriverLocations(BaseModel):
    driver_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDriverLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostEarnings(BaseModel):
    driver_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    gross_amount: Any = Field(...)
    platform_fee: Any = Field(...)
    net_amount: Any = Field(...)
    payout_status: str = Field(..., max_length=20)
    earned_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutEarningsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    gross_amount: Any = Field(...)
    platform_fee: Any = Field(...)
    net_amount: Any = Field(...)
    payout_status: str = Field(..., max_length=20)
    earned_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostRides(BaseModel):
    user_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    ride_category: str = Field(..., max_length=10)
    pickup_address: str = Field(..., max_length=100)
    pickup_latitude: Any = Field(...)
    pickup_longitude: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_latitude: Any = Field(...)
    drop_longitude: Any = Field(...)
    fare_estimate: Optional[Any]=None
    surge_multiplier: Any = Field(...)
    otp: Optional[str]=None
    distance_km: Optional[Any]=None
    start_dt: Optional[str]=None
    end_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRidesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=20)
    ride_category: str = Field(..., max_length=10)
    pickup_address: str = Field(..., max_length=100)
    pickup_latitude: Any = Field(...)
    pickup_longitude: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_latitude: Any = Field(...)
    drop_longitude: Any = Field(...)
    fare_estimate: Optional[Any]=None
    surge_multiplier: Any = Field(...)
    otp: Optional[str]=None
    distance_km: Optional[Any]=None
    start_dt: Optional[str]=None
    end_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    address_text: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    address_text: str = Field(..., max_length=100)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    vehicle_details: Optional[str]=None
    is_online: Union[int, float] = Field(...)
    profile_photo_url: Optional[str]=None
    rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    vehicle_details: Optional[str]=None
    is_online: Union[int, float] = Field(...)
    profile_photo_url: Optional[str]=None
    rating: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSavedAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRideRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ride_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRideRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ride_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSurgeZonesIdQueryParams(BaseModel):
    """Query parameter validation for get_surge_zones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSurgeZonesIdQueryParams(BaseModel):
    """Query parameter validation for delete_surge_zones_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriverLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEarningsIdQueryParams(BaseModel):
    """Query parameter validation for get_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEarningsIdQueryParams(BaseModel):
    """Query parameter validation for delete_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRidesIdQueryParams(BaseModel):
    """Query parameter validation for get_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRidesIdQueryParams(BaseModel):
    """Query parameter validation for delete_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
