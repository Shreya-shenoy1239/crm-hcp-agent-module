from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import json

from models.database import get_db, HCP, Interaction, Product
from models.schemas import (
    HCPCreate, HCPResponse,
    InteractionCreate, InteractionUpdate, InteractionResponse,
    ProductCreate, ProductResponse
)

router = APIRouter()


# ─── HCP Endpoints ────────────────────────────────────────────────────────────

@router.get("/hcps", response_model=List[HCPResponse])
def get_hcps(skip: int = 0, limit: int = 50, search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(HCP)
    if search:
        query = query.filter(
            (HCP.name.ilike(f"%{search}%")) |
            (HCP.hospital.ilike(f"%{search}%")) |
            (HCP.specialization.ilike(f"%{search}%"))
        )
    return query.offset(skip).limit(limit).all()


@router.post("/hcps", response_model=HCPResponse)
def create_hcp(hcp: HCPCreate, db: Session = Depends(get_db)):
    db_hcp = HCP(**hcp.model_dump())
    db.add(db_hcp)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


@router.get("/hcps/{hcp_id}", response_model=HCPResponse)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.delete("/hcps/{hcp_id}")
def delete_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    db.delete(hcp)
    db.commit()
    return {"message": "HCP deleted"}


# ─── Interaction Endpoints ─────────────────────────────────────────────────────

@router.get("/interactions", response_model=List[dict])
def get_interactions(
    skip: int = 0,
    limit: int = 50,
    hcp_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Interaction).join(HCP)
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    interactions = query.order_by(Interaction.created_at.desc()).offset(skip).limit(limit).all()

    results = []
    for inter in interactions:
        results.append({
            "id": inter.id,
            "hcp_id": inter.hcp_id,
            "hcp_name": inter.hcp.name if inter.hcp else None,
            "hcp_specialization": inter.hcp.specialization if inter.hcp else None,
            "rep_name": inter.rep_name,
            "interaction_type": inter.interaction_type,
            "products_discussed": json.loads(inter.products_discussed) if inter.products_discussed else [],
            "discussion_summary": inter.discussion_summary,
            "sentiment": inter.sentiment,
            "concerns_raised": inter.concerns_raised,
            "samples_provided": json.loads(inter.samples_provided) if inter.samples_provided else [],
            "follow_up_date": str(inter.follow_up_date) if inter.follow_up_date else None,
            "follow_up_notes": inter.follow_up_notes,
            "raw_notes": inter.raw_notes,
            "location": inter.location,
            "duration_minutes": inter.duration_minutes,
            "created_at": str(inter.created_at) if inter.created_at else None,
            "updated_at": str(inter.updated_at) if inter.updated_at else None,
        })

    return results


@router.post("/interactions", response_model=dict)
def create_interaction(interaction: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    data = interaction.model_dump()
    data["products_discussed"] = json.dumps(data.get("products_discussed", []))
    data["samples_provided"] = json.dumps(data.get("samples_provided", []))

    db_interaction = Interaction(**data)
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)

    return {
        "id": db_interaction.id,
        "message": "Interaction created successfully",
        "hcp_name": hcp.name,
    }


@router.get("/interactions/{interaction_id}", response_model=dict)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    return {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "hcp_name": interaction.hcp.name if interaction.hcp else None,
        "rep_name": interaction.rep_name,
        "interaction_type": interaction.interaction_type,
        "products_discussed": json.loads(interaction.products_discussed) if interaction.products_discussed else [],
        "discussion_summary": interaction.discussion_summary,
        "sentiment": interaction.sentiment,
        "concerns_raised": interaction.concerns_raised,
        "samples_provided": json.loads(interaction.samples_provided) if interaction.samples_provided else [],
        "follow_up_date": str(interaction.follow_up_date) if interaction.follow_up_date else None,
        "follow_up_notes": interaction.follow_up_notes,
        "raw_notes": interaction.raw_notes,
        "location": interaction.location,
        "duration_minutes": interaction.duration_minutes,
        "created_at": str(interaction.created_at) if interaction.created_at else None,
        "updated_at": str(interaction.updated_at) if interaction.updated_at else None,
    }


@router.put("/interactions/{interaction_id}", response_model=dict)
def update_interaction(interaction_id: int, update: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field in ["products_discussed", "samples_provided"] and isinstance(value, list):
            value = json.dumps(value)
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return {"id": interaction_id, "message": "Interaction updated successfully"}


@router.delete("/interactions/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    db.delete(interaction)
    db.commit()
    return {"message": "Interaction deleted"}


# ─── Products Endpoints ────────────────────────────────────────────────────────

@router.get("/products", response_model=List[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()


@router.post("/products", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product
