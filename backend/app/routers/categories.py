from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ComplaintCategory, User
from ..schemas import CategoryOut, CategoryUpdate
from .auth import require_role

router = APIRouter(prefix="/categories", tags=["Category Management"])


# super admin edits only the description (the four names are fixed, so there is no create and no delete)
@router.patch("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("ADMIN")),
):
    category = db.query(ComplaintCategory).filter(ComplaintCategory.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found.")

    category.description = payload.description
    db.commit()
    db.refresh(category)
    return category
