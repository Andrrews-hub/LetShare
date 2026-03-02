import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from backend.core.deps import get_db
from backend.service import share_service
from backend.schema.share import (
    ShareLinkCreate, ShareLinkUpdate, ShareLinkOut,
    ShareLinkListOut, ShareAccessIn, ShareLinkPublicOut,
    ShareLinkDeactivateIn
)

router = APIRouter()


@router.post("/", response_model=dict)
def create_share_link(payload: ShareLinkCreate, db: Session = Depends(get_db)):
    """Create a new share link."""
    return share_service.create_share_link(
        db=db,
        owner_device_id=payload.owner_device_id,
        file_record_id=payload.file_record_id,
        transfer_id=payload.transfer_id,
        allow_download=payload.allow_download,
        allow_upload=payload.allow_upload,
        password=payload.password,
        expires_at=payload.expires_at,
        max_accesses=payload.max_accesses,
        title=payload.title
    )


@router.get("/access/{token}", response_model=dict)
def access_share_link(
    token: str,
    password: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Access a share link (public endpoint)."""
    return share_service.access_share_link(
        db=db,
        token=token,
        password=password
    )


@router.get("/device/{device_id}", response_model=dict)
def list_share_links(
    device_id: int,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List share links for a device."""
    return share_service.list_share_links(
        db=db,
        owner_device_id=device_id,
        limit=limit,
        offset=offset
    )


@router.delete("/{share_id}")
def delete_share_link(
    share_id: int,
    owner_device_id: int,
    db: Session = Depends(get_db)
):
    """Delete a share link."""
    return share_service.delete_share_link(
        db=db,
        owner_device_id=owner_device_id,
        share_id=share_id
    )


@router.post("/deactivate")
def deactivate_share_link(payload: ShareLinkDeactivateIn, db: Session = Depends(get_db)):
    """Deactivate a share link."""
    return share_service.deactivate_share_link(
        db=db,
        owner_device_id=payload.owner_device_id,
        share_id=payload.share_id
    )
