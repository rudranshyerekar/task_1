"""
Seed data script for the AI-First CRM.

Populates the default database with:
- 10 realistic Indian pharma HCPs (doctors)
- 10 realistic Indian pharma products
"""

import asyncio
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# Import your database and models from your application
from app.core.database import async_session_factory, engine
from app.models.hcp import HCP
from app.models.product import Product

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Seed Data ───────────────────────────────────────────────────────────────

HCPS = [
    {"name": "Dr. Ananya Sharma", "specialty": "Cardiologist", "hospital_affiliation": "Ruby Hall Clinic", "tier": "KOL", "contact_preference": "Email"},
    {"name": "Dr. Rajesh Patel", "specialty": "Endocrinologist", "hospital_affiliation": "Apollo Hospital", "tier": "High-value", "contact_preference": "Phone"},
    {"name": "Dr. Priya Menon", "specialty": "Neurologist", "hospital_affiliation": "Fortis Hospital", "tier": "KOL", "contact_preference": "In-person"},
    {"name": "Dr. Vikram Singh", "specialty": "Oncologist", "hospital_affiliation": "Tata Memorial", "tier": "Standard", "contact_preference": "Email"},
    {"name": "Dr. Sneha Desai", "specialty": "Rheumatologist", "hospital_affiliation": "Lilavati Hospital", "tier": "High-value", "contact_preference": "In-person"},
    {"name": "Dr. Arjun Reddy", "specialty": "Orthopedic", "hospital_affiliation": "Manipal Hospital", "tier": "Standard", "contact_preference": "Phone"},
    {"name": "Dr. Kavita Joshi", "specialty": "Gastroenterologist", "hospital_affiliation": "Max Super Speciality", "tier": "High-value", "contact_preference": "Email"},
    {"name": "Dr. Sanjay Gupta", "specialty": "Pulmonologist", "hospital_affiliation": "Medanta", "tier": "KOL", "contact_preference": "Phone"},
    {"name": "Dr. Neha Kapoor", "specialty": "Dermatologist", "hospital_affiliation": "Artemis Hospital", "tier": "Standard", "contact_preference": "In-person"},
    {"name": "Dr. Rahul Verma", "specialty": "Psychiatrist", "hospital_affiliation": "VIMHANS", "tier": "High-value", "contact_preference": "Email"},
]

PRODUCTS = [
    {"name": "Cardivex 10mg", "therapeutic_area": "Cardiovascular"},
    {"name": "Gluconorm SR", "therapeutic_area": "Diabetes"},
    {"name": "Neurozen 75mg", "therapeutic_area": "Neurology"},
    {"name": "Oncosoft", "therapeutic_area": "Oncology"},
    {"name": "RheumaRelief", "therapeutic_area": "Rheumatology"},
    {"name": "OrthoFlex 500", "therapeutic_area": "Orthopedics"},
    {"name": "GastroSoothe", "therapeutic_area": "Gastroenterology"},
    {"name": "PulmoClear", "therapeutic_area": "Pulmonology"},
    {"name": "DermaGlow", "therapeutic_area": "Dermatology"},
    {"name": "PsycheCalm", "therapeutic_area": "Psychiatry"},
]


async def seed_hcps(session: AsyncSession):
    for hcp_data in HCPS:
        stmt = select(HCP).filter_by(name=hcp_data["name"])
        result = await session.execute(stmt)
        existing_hcp = result.scalar_one_or_none()

        if not existing_hcp:
            new_hcp = HCP(**hcp_data)
            session.add(new_hcp)
            logger.info(f"Added HCP: {hcp_data['name']}")
        else:
            logger.debug(f"HCP '{hcp_data['name']}' already exists.")


async def seed_products(session: AsyncSession):
    for product_data in PRODUCTS:
        stmt = select(Product).filter_by(name=product_data["name"])
        result = await session.execute(stmt)
        existing_product = result.scalar_one_or_none()

        if not existing_product:
            new_product = Product(**product_data)
            session.add(new_product)
            logger.info(f"Added Product: {product_data['name']}")
        else:
            logger.debug(f"Product '{product_data['name']}' already exists.")


async def main():
    async with async_session_factory() as session:
        logger.info("Starting database seed...")
        try:
            await seed_hcps(session)
            await seed_products(session)
            await session.commit()
            logger.info("Seeding complete.")
        except Exception as e:
            await session.rollback()
            logger.error(f"Error during seeding: {e}")
        finally:
            await session.close()
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
