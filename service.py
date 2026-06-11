from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_ride_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.RideRatings)

    ride_ratings_all = query.all()
    ride_ratings_all = (
        [new_data.to_dict() for new_data in ride_ratings_all]
        if ride_ratings_all
        else ride_ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_all": ride_ratings_all},
    }
    return res


async def get_surge_zones(
    request: Request,
    db: Session,
):

    query = db.query(models.SurgeZones)

    surge_zones_all = query.all()
    surge_zones_all = (
        [new_data.to_dict() for new_data in surge_zones_all]
        if surge_zones_all
        else surge_zones_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"surge_zones_all": surge_zones_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_rides(
    request: Request,
    db: Session,
):

    query = db.query(models.Rides)

    rides_all = query.all()
    rides_all = (
        [new_data.to_dict() for new_data in rides_all] if rides_all else rides_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_all": rides_all},
    }
    return res


async def get_earnings(
    request: Request,
    db: Session,
):

    query = db.query(models.Earnings)

    earnings_all = query.all()
    earnings_all = (
        [new_data.to_dict() for new_data in earnings_all]
        if earnings_all
        else earnings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"earnings_all": earnings_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IRf_HXXVsVDxxgRx1yW2HUOfnStaSUTeZX4fyc2Vo-Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_saved_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedAddresses)

    saved_addresses_all = query.all()
    saved_addresses_all = (
        [new_data.to_dict() for new_data in saved_addresses_all]
        if saved_addresses_all
        else saved_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_all": saved_addresses_all},
    }
    return res


async def get_saved_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))

    saved_addresses_one = query.first()

    saved_addresses_one = (
        (
            saved_addresses_one.to_dict()
            if hasattr(saved_addresses_one, "to_dict")
            else vars(saved_addresses_one)
        )
        if saved_addresses_one
        else saved_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_one": saved_addresses_one},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_ride_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))

    ride_ratings_one = query.first()

    ride_ratings_one = (
        (
            ride_ratings_one.to_dict()
            if hasattr(ride_ratings_one, "to_dict")
            else vars(ride_ratings_one)
        )
        if ride_ratings_one
        else ride_ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_one": ride_ratings_one},
    }
    return res


async def post_ride_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRideRatings,
):
    ride_id: Union[int, float] = raw_data.ride_id
    rated_by_user_id: Union[int, float] = raw_data.rated_by_user_id
    rated_profile_id: Union[int, float] = raw_data.rated_profile_id
    score: float = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "comment": comment,
        "ride_id": ride_id,
        "created_at_dt": created_at_dt,
        "rated_by_user_id": rated_by_user_id,
        "rated_profile_id": rated_profile_id,
    }
    new_ride_ratings = models.RideRatings(**record_to_be_added)
    db.add(new_ride_ratings)
    db.commit()
    db.refresh(new_ride_ratings)
    ride_ratings_inserted_record = new_ride_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_inserted_record": ride_ratings_inserted_record},
    }
    return res


async def put_ride_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRideRatingsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    rated_by_user_id: Union[int, float] = raw_data.rated_by_user_id
    rated_profile_id: Union[int, float] = raw_data.rated_profile_id
    score: float = raw_data.score
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))
    ride_ratings_edited_record = query.first()

    if ride_ratings_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "comment": comment,
            "ride_id": ride_id,
            "created_at_dt": created_at_dt,
            "rated_by_user_id": rated_by_user_id,
            "rated_profile_id": rated_profile_id,
        }.items():
            setattr(ride_ratings_edited_record, key, value)

        db.commit()

        db.refresh(ride_ratings_edited_record)

        ride_ratings_edited_record = (
            ride_ratings_edited_record.to_dict()
            if hasattr(ride_ratings_edited_record, "to_dict")
            else vars(ride_ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_edited_record": ride_ratings_edited_record},
    }
    return res


async def delete_ride_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ride_ratings_deleted = record_to_delete.to_dict()
    else:
        ride_ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_deleted": ride_ratings_deleted},
    }
    return res


async def get_otp_verifications(
    request: Request,
    db: Session,
):

    query = db.query(models.OtpVerifications)

    otp_verifications_all = query.all()
    otp_verifications_all = (
        [new_data.to_dict() for new_data in otp_verifications_all]
        if otp_verifications_all
        else otp_verifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_all": otp_verifications_all},
    }
    return res


async def get_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    otp_verifications_one = query.first()

    otp_verifications_one = (
        (
            otp_verifications_one.to_dict()
            if hasattr(otp_verifications_one, "to_dict")
            else vars(otp_verifications_one)
        )
        if otp_verifications_one
        else otp_verifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_one": otp_verifications_one},
    }
    return res


async def post_otp_verifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostOtpVerifications,
):
    user_id: Union[int, float] = raw_data.user_id
    phone: str = raw_data.phone
    otp_code: str = raw_data.otp_code
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "phone": phone,
        "is_used": is_used,
        "user_id": user_id,
        "otp_code": otp_code,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_otp_verifications = models.OtpVerifications(**record_to_be_added)
    db.add(new_otp_verifications)
    db.commit()
    db.refresh(new_otp_verifications)
    otp_verifications_inserted_record = new_otp_verifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "otp_verifications_inserted_record": otp_verifications_inserted_record
        },
    }
    return res


async def put_otp_verifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOtpVerificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    phone: str = raw_data.phone
    otp_code: str = raw_data.otp_code
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))
    otp_verifications_edited_record = query.first()

    if otp_verifications_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "is_used": is_used,
            "user_id": user_id,
            "otp_code": otp_code,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(otp_verifications_edited_record, key, value)

        db.commit()

        db.refresh(otp_verifications_edited_record)

        otp_verifications_edited_record = (
            otp_verifications_edited_record.to_dict()
            if hasattr(otp_verifications_edited_record, "to_dict")
            else vars(otp_verifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_edited_record": otp_verifications_edited_record},
    }
    return res


async def delete_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        otp_verifications_deleted = record_to_delete.to_dict()
    else:
        otp_verifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_deleted": otp_verifications_deleted},
    }
    return res


async def get_admin_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminAuditLogs)

    admin_audit_logs_all = query.all()
    admin_audit_logs_all = (
        [new_data.to_dict() for new_data in admin_audit_logs_all]
        if admin_audit_logs_all
        else admin_audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_all": admin_audit_logs_all},
    }
    return res


async def get_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    admin_audit_logs_one = query.first()

    admin_audit_logs_one = (
        (
            admin_audit_logs_one.to_dict()
            if hasattr(admin_audit_logs_one, "to_dict")
            else vars(admin_audit_logs_one)
        )
        if admin_audit_logs_one
        else admin_audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_one": admin_audit_logs_one},
    }
    return res


async def post_admin_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminAuditLogs,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action: str = raw_data.action
    target_table: str = raw_data.target_table
    target_record_id: Union[int, float] = raw_data.target_record_id
    payload: str = raw_data.payload
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    record_to_be_added = {
        "action": action,
        "payload": payload,
        "target_table": target_table,
        "admin_user_id": admin_user_id,
        "performed_at_dt": performed_at_dt,
        "target_record_id": target_record_id,
    }
    new_admin_audit_logs = models.AdminAuditLogs(**record_to_be_added)
    db.add(new_admin_audit_logs)
    db.commit()
    db.refresh(new_admin_audit_logs)
    admin_audit_logs_inserted_record = new_admin_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_inserted_record": admin_audit_logs_inserted_record},
    }
    return res


async def put_admin_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminAuditLogsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action: str = raw_data.action
    target_table: str = raw_data.target_table
    target_record_id: Union[int, float] = raw_data.target_record_id
    payload: str = raw_data.payload
    performed_at_dt: str = convert_to_datetime(raw_data.performed_at_dt)

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))
    admin_audit_logs_edited_record = query.first()

    if admin_audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "payload": payload,
            "target_table": target_table,
            "admin_user_id": admin_user_id,
            "performed_at_dt": performed_at_dt,
            "target_record_id": target_record_id,
        }.items():
            setattr(admin_audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(admin_audit_logs_edited_record)

        admin_audit_logs_edited_record = (
            admin_audit_logs_edited_record.to_dict()
            if hasattr(admin_audit_logs_edited_record, "to_dict")
            else vars(admin_audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_edited_record": admin_audit_logs_edited_record},
    }
    return res


async def delete_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_audit_logs_deleted = record_to_delete.to_dict()
    else:
        admin_audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_deleted": admin_audit_logs_deleted},
    }
    return res


async def get_surge_zones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SurgeZones)
    query = query.filter(and_(models.SurgeZones.id == id))

    surge_zones_one = query.first()

    surge_zones_one = (
        (
            surge_zones_one.to_dict()
            if hasattr(surge_zones_one, "to_dict")
            else vars(surge_zones_one)
        )
        if surge_zones_one
        else surge_zones_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"surge_zones_one": surge_zones_one},
    }
    return res


async def get_driver_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverLocations)

    driver_locations_all = query.all()
    driver_locations_all = (
        [new_data.to_dict() for new_data in driver_locations_all]
        if driver_locations_all
        else driver_locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_locations_all": driver_locations_all},
    }
    return res


async def post_surge_zones(
    request: Request,
    db: Session,
    raw_data: schemas.PostSurgeZones,
):
    zone_name: str = raw_data.zone_name
    center_latitude: float = raw_data.center_latitude
    center_longitude: float = raw_data.center_longitude
    radius_km: float = raw_data.radius_km
    multiplier: float = raw_data.multiplier
    multiplier_cap: float = raw_data.multiplier_cap
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "radius_km": radius_km,
        "zone_name": zone_name,
        "multiplier": multiplier,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "multiplier_cap": multiplier_cap,
        "center_latitude": center_latitude,
        "center_longitude": center_longitude,
    }
    new_surge_zones = models.SurgeZones(**record_to_be_added)
    db.add(new_surge_zones)
    db.commit()
    db.refresh(new_surge_zones)
    surge_zones_inserted_record = new_surge_zones.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"surge_zones_inserted_record": surge_zones_inserted_record},
    }
    return res


async def put_surge_zones_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSurgeZonesId,
):
    id: str = raw_data.id
    zone_name: str = raw_data.zone_name
    center_latitude: float = raw_data.center_latitude
    center_longitude: float = raw_data.center_longitude
    radius_km: float = raw_data.radius_km
    multiplier: float = raw_data.multiplier
    multiplier_cap: float = raw_data.multiplier_cap
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SurgeZones)
    query = query.filter(and_(models.SurgeZones.id == id))
    surge_zones_edited_record = query.first()

    if surge_zones_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "radius_km": radius_km,
            "zone_name": zone_name,
            "multiplier": multiplier,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "multiplier_cap": multiplier_cap,
            "center_latitude": center_latitude,
            "center_longitude": center_longitude,
        }.items():
            setattr(surge_zones_edited_record, key, value)

        db.commit()

        db.refresh(surge_zones_edited_record)

        surge_zones_edited_record = (
            surge_zones_edited_record.to_dict()
            if hasattr(surge_zones_edited_record, "to_dict")
            else vars(surge_zones_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"surge_zones_edited_record": surge_zones_edited_record},
    }
    return res


async def delete_surge_zones_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SurgeZones)
    query = query.filter(and_(models.SurgeZones.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        surge_zones_deleted = record_to_delete.to_dict()
    else:
        surge_zones_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"surge_zones_deleted": surge_zones_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    message: str = raw_data.message
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "message": message,
        "ride_id": ride_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    message: str = raw_data.message
    type: str = raw_data.type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "message": message,
            "ride_id": ride_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    ride_id: Union[int, float] = raw_data.ride_id
    base_amount: float = raw_data.base_amount
    surge_amount: float = raw_data.surge_amount
    tax_amount: float = raw_data.tax_amount
    amount: float = raw_data.amount
    method: str = raw_data.method
    status: str = raw_data.status
    transaction_ref: str = raw_data.transaction_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "amount": amount,
        "method": method,
        "status": status,
        "ride_id": ride_id,
        "tax_amount": tax_amount,
        "base_amount": base_amount,
        "surge_amount": surge_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "transaction_ref": transaction_ref,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    base_amount: float = raw_data.base_amount
    surge_amount: float = raw_data.surge_amount
    tax_amount: float = raw_data.tax_amount
    amount: float = raw_data.amount
    method: str = raw_data.method
    status: str = raw_data.status
    transaction_ref: str = raw_data.transaction_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "method": method,
            "status": status,
            "ride_id": ride_id,
            "tax_amount": tax_amount,
            "base_amount": base_amount,
            "surge_amount": surge_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "transaction_ref": transaction_ref,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def get_driver_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverLocations)
    query = query.filter(and_(models.DriverLocations.id == id))

    driver_locations_one = query.first()

    driver_locations_one = (
        (
            driver_locations_one.to_dict()
            if hasattr(driver_locations_one, "to_dict")
            else vars(driver_locations_one)
        )
        if driver_locations_one
        else driver_locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_locations_one": driver_locations_one},
    }
    return res


async def post_driver_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverLocations,
):
    driver_id: Union[int, float] = raw_data.driver_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "latitude": latitude,
        "driver_id": driver_id,
        "longitude": longitude,
        "recorded_at_dt": recorded_at_dt,
    }
    new_driver_locations = models.DriverLocations(**record_to_be_added)
    db.add(new_driver_locations)
    db.commit()
    db.refresh(new_driver_locations)
    driver_locations_inserted_record = new_driver_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_locations_inserted_record": driver_locations_inserted_record},
    }
    return res


async def put_driver_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverLocationsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.DriverLocations)
    query = query.filter(and_(models.DriverLocations.id == id))
    driver_locations_edited_record = query.first()

    if driver_locations_edited_record:
        for key, value in {
            "id": id,
            "latitude": latitude,
            "driver_id": driver_id,
            "longitude": longitude,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(driver_locations_edited_record, key, value)

        db.commit()

        db.refresh(driver_locations_edited_record)

        driver_locations_edited_record = (
            driver_locations_edited_record.to_dict()
            if hasattr(driver_locations_edited_record, "to_dict")
            else vars(driver_locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_locations_edited_record": driver_locations_edited_record},
    }
    return res


async def delete_driver_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverLocations)
    query = query.filter(and_(models.DriverLocations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_locations_deleted = record_to_delete.to_dict()
    else:
        driver_locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_locations_deleted": driver_locations_deleted},
    }
    return res


async def get_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Earnings)
    query = query.filter(and_(models.Earnings.id == id))

    earnings_one = query.first()

    earnings_one = (
        (
            earnings_one.to_dict()
            if hasattr(earnings_one, "to_dict")
            else vars(earnings_one)
        )
        if earnings_one
        else earnings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"earnings_one": earnings_one},
    }
    return res


async def post_earnings(
    request: Request,
    db: Session,
    raw_data: schemas.PostEarnings,
):
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_amount: float = raw_data.gross_amount
    platform_fee: float = raw_data.platform_fee
    net_amount: float = raw_data.net_amount
    payout_status: str = raw_data.payout_status
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "driver_id": driver_id,
        "net_amount": net_amount,
        "earned_at_dt": earned_at_dt,
        "gross_amount": gross_amount,
        "platform_fee": platform_fee,
        "payout_status": payout_status,
    }
    new_earnings = models.Earnings(**record_to_be_added)
    db.add(new_earnings)
    db.commit()
    db.refresh(new_earnings)
    earnings_inserted_record = new_earnings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"earnings_inserted_record": earnings_inserted_record},
    }
    return res


async def put_earnings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEarningsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_amount: float = raw_data.gross_amount
    platform_fee: float = raw_data.platform_fee
    net_amount: float = raw_data.net_amount
    payout_status: str = raw_data.payout_status
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.Earnings)
    query = query.filter(and_(models.Earnings.id == id))
    earnings_edited_record = query.first()

    if earnings_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "driver_id": driver_id,
            "net_amount": net_amount,
            "earned_at_dt": earned_at_dt,
            "gross_amount": gross_amount,
            "platform_fee": platform_fee,
            "payout_status": payout_status,
        }.items():
            setattr(earnings_edited_record, key, value)

        db.commit()

        db.refresh(earnings_edited_record)

        earnings_edited_record = (
            earnings_edited_record.to_dict()
            if hasattr(earnings_edited_record, "to_dict")
            else vars(earnings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"earnings_edited_record": earnings_edited_record},
    }
    return res


async def delete_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Earnings)
    query = query.filter(and_(models.Earnings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        earnings_deleted = record_to_delete.to_dict()
    else:
        earnings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"earnings_deleted": earnings_deleted},
    }
    return res


async def get_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    rides_one = query.first()

    rides_one = (
        (rides_one.to_dict() if hasattr(rides_one, "to_dict") else vars(rides_one))
        if rides_one
        else rides_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_one": rides_one},
    }
    return res


async def post_rides(
    request: Request,
    db: Session,
    raw_data: schemas.PostRides,
):
    user_id: Union[int, float] = raw_data.user_id
    driver_id: Union[int, float] = raw_data.driver_id
    status: str = raw_data.status
    ride_category: str = raw_data.ride_category
    pickup_address: str = raw_data.pickup_address
    pickup_latitude: float = raw_data.pickup_latitude
    pickup_longitude: float = raw_data.pickup_longitude
    drop_address: str = raw_data.drop_address
    drop_latitude: float = raw_data.drop_latitude
    drop_longitude: float = raw_data.drop_longitude
    fare_estimate: float = raw_data.fare_estimate
    surge_multiplier: float = raw_data.surge_multiplier
    otp: str = raw_data.otp
    distance_km: float = raw_data.distance_km
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "otp": otp,
        "end_dt": end_dt,
        "status": status,
        "user_id": user_id,
        "start_dt": start_dt,
        "driver_id": driver_id,
        "distance_km": distance_km,
        "drop_address": drop_address,
        "created_at_dt": created_at_dt,
        "drop_latitude": drop_latitude,
        "fare_estimate": fare_estimate,
        "ride_category": ride_category,
        "updated_at_dt": updated_at_dt,
        "drop_longitude": drop_longitude,
        "pickup_address": pickup_address,
        "pickup_latitude": pickup_latitude,
        "pickup_longitude": pickup_longitude,
        "surge_multiplier": surge_multiplier,
    }
    new_rides = models.Rides(**record_to_be_added)
    db.add(new_rides)
    db.commit()
    db.refresh(new_rides)
    rides_inserted_record = new_rides.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_inserted_record": rides_inserted_record},
    }
    return res


async def put_rides_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRidesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    driver_id: Union[int, float] = raw_data.driver_id
    status: str = raw_data.status
    ride_category: str = raw_data.ride_category
    pickup_address: str = raw_data.pickup_address
    pickup_latitude: float = raw_data.pickup_latitude
    pickup_longitude: float = raw_data.pickup_longitude
    drop_address: str = raw_data.drop_address
    drop_latitude: float = raw_data.drop_latitude
    drop_longitude: float = raw_data.drop_longitude
    fare_estimate: float = raw_data.fare_estimate
    surge_multiplier: float = raw_data.surge_multiplier
    otp: str = raw_data.otp
    distance_km: float = raw_data.distance_km
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))
    rides_edited_record = query.first()

    if rides_edited_record:
        for key, value in {
            "id": id,
            "otp": otp,
            "end_dt": end_dt,
            "status": status,
            "user_id": user_id,
            "start_dt": start_dt,
            "driver_id": driver_id,
            "distance_km": distance_km,
            "drop_address": drop_address,
            "created_at_dt": created_at_dt,
            "drop_latitude": drop_latitude,
            "fare_estimate": fare_estimate,
            "ride_category": ride_category,
            "updated_at_dt": updated_at_dt,
            "drop_longitude": drop_longitude,
            "pickup_address": pickup_address,
            "pickup_latitude": pickup_latitude,
            "pickup_longitude": pickup_longitude,
            "surge_multiplier": surge_multiplier,
        }.items():
            setattr(rides_edited_record, key, value)

        db.commit()

        db.refresh(rides_edited_record)

        rides_edited_record = (
            rides_edited_record.to_dict()
            if hasattr(rides_edited_record, "to_dict")
            else vars(rides_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_edited_record": rides_edited_record},
    }
    return res


async def delete_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rides_deleted = record_to_delete.to_dict()
    else:
        rides_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_deleted": rides_deleted},
    }
    return res


async def post_saved_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address_text: str = raw_data.address_text
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "user_id": user_id,
        "latitude": latitude,
        "longitude": longitude,
        "address_text": address_text,
        "created_at_dt": created_at_dt,
    }
    new_saved_addresses = models.SavedAddresses(**record_to_be_added)
    db.add(new_saved_addresses)
    db.commit()
    db.refresh(new_saved_addresses)
    saved_addresses_inserted_record = new_saved_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_inserted_record": saved_addresses_inserted_record},
    }
    return res


async def put_saved_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address_text: str = raw_data.address_text
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))
    saved_addresses_edited_record = query.first()

    if saved_addresses_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "user_id": user_id,
            "latitude": latitude,
            "longitude": longitude,
            "address_text": address_text,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(saved_addresses_edited_record, key, value)

        db.commit()

        db.refresh(saved_addresses_edited_record)

        saved_addresses_edited_record = (
            saved_addresses_edited_record.to_dict()
            if hasattr(saved_addresses_edited_record, "to_dict")
            else vars(saved_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_edited_record": saved_addresses_edited_record},
    }
    return res


async def delete_saved_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_addresses_deleted = record_to_delete.to_dict()
    else:
        saved_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_deleted": saved_addresses_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """IRf_HXXVsVDxxgRx1yW2HUOfnStaSUTeZX4fyc2Vo-Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    vehicle_details: str = raw_data.vehicle_details
    is_online: Union[int, float] = raw_data.is_online
    profile_photo_url: str = raw_data.profile_photo_url
    rating: float = raw_data.rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "rating": rating,
        "user_id": user_id,
        "is_online": is_online,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "vehicle_details": vehicle_details,
        "profile_photo_url": profile_photo_url,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    vehicle_details: str = raw_data.vehicle_details
    is_online: Union[int, float] = raw_data.is_online
    profile_photo_url: str = raw_data.profile_photo_url
    rating: float = raw_data.rating
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "rating": rating,
            "user_id": user_id,
            "is_online": is_online,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "vehicle_details": vehicle_details,
            "profile_photo_url": profile_photo_url,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzc2pqamFzYUBuaWsuZWR1LnBsIiwgInVzZXJfaWQiOiAiOTdkYjk4YzhiMTEwNDMwMGE4ODVmOWNlN2MxN2Q3YWQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiOTdkYjk4YzhiMTEwNDMwMGE4ODVmOWNlN2MxN2Q3YWQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE3NzUzNDcsICJleHBpcnlfdGltZSI6IDE3ODE3NzUzNDd9HnzK4GCb3JFsj5u7S1M17DcJzNftzs_nYadGf4YPmGrmuXkFFfpthCq-Lq_BI5JRKgePD2cKMt9VQlNkhlG3Dw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f063ed183eb142fcbd79c98eb333e558",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """IRf_HXXVsVDxxgRx1yW2HUOfnStaSUTeZX4fyc2Vo-Y=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
