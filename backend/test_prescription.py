import unittest
import asyncio
import os
import sys
import uuid
from datetime import datetime

# Ensure the root of the backend directory is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.database import Base
from app.models import User, Prescription
from app.schemas import PrescriptionCreate

class TestPrescriptionDB(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # Use an in-memory SQLite database for testing
        self.engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
        self.AsyncSessionLocal = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
        
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def asyncTearDown(self):
        await self.engine.dispose()

    async def test_create_and_fetch_prescription(self):
        async with self.AsyncSessionLocal() as session:
            # Create a test user
            user = User(
                email="testdoc@clinic.com",
                password_hash="fakehash",
                full_name="Dr. Test Doctor",
                role="user",
                license_number="LIC-123456",
                clinic_name="Test Clinic",
                signature_text="Dr. Test Doctor, MD"
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

            # Create a test prescription
            rx_id = f"RX-{uuid.uuid4().hex[:8].upper()}"
            rx = Prescription(
                id=rx_id,
                user_id=user.id,
                patient_name="John Doe",
                patient_age=45,
                patient_gender="Male",
                vitals_bp="120/80",
                vitals_pulse=72,
                symptoms="Fever, cough",
                diagnosis="Mild Viral Infection",
                medications='[{"name": "Paracetamol", "dosage": "650mg", "frequency": "TID", "duration": "3 days"}]',
                created_at=datetime.utcnow()
            )
            session.add(rx)
            await session.commit()
            await session.refresh(rx)

            # Retrieve prescription
            self.assertEqual(rx.patient_name, "John Doe")
            self.assertEqual(rx.patient_age, 45)
            self.assertEqual(rx.vitals_bp, "120/80")
            self.assertEqual(rx.user_id, user.id)

if __name__ == "__main__":
    unittest.main()
