from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
import uuid
from datetime import datetime

from app.database import get_db
from app.routers.auth import get_current_user
from app.models import User, Prescription
from app.schemas import PrescriptionCreate, PrescriptionResponse

router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])

@router.post("", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_prescription(
    prescription_in: PrescriptionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    prescription_id = f"RX-{uuid.uuid4().hex[:8].upper()}"
    new_prescription = Prescription(
        id=prescription_id,
        user_id=current_user.id,
        patient_name=prescription_in.patient_name,
        patient_age=prescription_in.patient_age,
        patient_gender=prescription_in.patient_gender,
        vitals_bp=prescription_in.vitals_bp,
        vitals_pulse=prescription_in.vitals_pulse,
        symptoms=prescription_in.symptoms,
        diagnosis=prescription_in.diagnosis,
        medications=prescription_in.medications,
        created_at=datetime.utcnow()
    )
    db.add(new_prescription)
    await db.commit()
    await db.refresh(new_prescription)
    return new_prescription

@router.get("", response_model=List[PrescriptionResponse])
async def list_prescriptions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Prescription)
        .where(Prescription.user_id == current_user.id)
        .order_by(Prescription.created_at.desc())
    )
    prescriptions = result.scalars().all()
    return prescriptions

@router.get("/{prescription_id}", response_model=PrescriptionResponse)
async def get_prescription(
    prescription_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Prescription)
        .where(Prescription.id == prescription_id, Prescription.user_id == current_user.id)
    )
    prescription = result.scalars().first()
    if not prescription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescription not found"
        )
    return prescription

@router.delete("/{prescription_id}", status_code=status.HTTP_200_OK)
async def delete_prescription(
    prescription_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Prescription)
        .where(Prescription.id == prescription_id, Prescription.user_id == current_user.id)
    )
    prescription = result.scalars().first()
    if not prescription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prescription not found"
        )
    await db.delete(prescription)
    await db.commit()
    return {"message": "Prescription deleted successfully"}
