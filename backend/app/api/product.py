"""
Product API endpoints.

Routes:
    GET /api/products          — list all products
    GET /api/products/{id}     — single product detail
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models.product import Product
from app.schemas.product import ProductRead

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/products", response_model=list[ProductRead])
async def list_products(
    db: AsyncSession = Depends(get_db),
):
    """List all available pharma products."""
    stmt = select(Product).order_by(Product.name)
    result = await db.execute(stmt)
    products = result.scalars().all()
    return [ProductRead.model_validate(p) for p in products]


@router.get("/products/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get a single product by ID."""
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    return ProductRead.model_validate(product)
