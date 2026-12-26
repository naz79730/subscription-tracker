from fastapi import APIRouter, Depends, HTTPException
from psycopg import errors
from pydantic import BaseModel, Field, field_validator

from app.db import get_db

router = APIRouter(prefix="/api/categories", tags=["categories"])


class CategoryIn(BaseModel):
    name: str = Field(max_length=50)

    @field_validator("name")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be empty")
        return value


@router.get("")
def list_categories(db=Depends(get_db)):
    return db.execute("SELECT id, name FROM categories ORDER BY name").fetchall()


@router.post("", status_code=201)
def create_category(category: CategoryIn, db=Depends(get_db)):
    try:
        return db.execute(
            "INSERT INTO categories (name) VALUES (%s) RETURNING id, name", (category.name,)
        ).fetchone()
    except errors.UniqueViolation:
        raise HTTPException(409, "This category already exists")


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, db=Depends(get_db)):
    deleted = db.execute("DELETE FROM categories WHERE id = %s", (category_id,)).rowcount
    if not deleted:
        raise HTTPException(404, "Category not found")
