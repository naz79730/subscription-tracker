from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from psycopg import errors
from pydantic import BaseModel, Field, field_validator

from app.db import get_db

router = APIRouter(prefix="/api", tags=["subscriptions"])

SELECT = """
    SELECT s.id, s.name, s.price::float8 AS price, s.billing_cycle, s.next_payment,
           s.category_id, c.name AS category, s.active
    FROM subscriptions s
    LEFT JOIN categories c ON c.id = s.category_id
"""


class SubscriptionIn(BaseModel):
    name: str = Field(max_length=100)
    price: float = Field(gt=0, le=100000)
    billing_cycle: Literal["monthly", "yearly"]
    next_payment: date
    category_id: int | None = None
    active: bool = True

    @field_validator("name")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be empty")
        return value


def find(db, subscription_id: int):
    row = db.execute(SELECT + " WHERE s.id = %s", (subscription_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Subscription not found")
    return row


def save(db, query: str, values: tuple) -> int:
    try:
        row = db.execute(query, values).fetchone()
    except errors.ForeignKeyViolation:
        raise HTTPException(400, "Category does not exist")
    if row is None:
        raise HTTPException(404, "Subscription not found")
    return row["id"]


@router.get("/subscriptions")
def list_subscriptions(category_id: int | None = None, db=Depends(get_db)):
    query, values = SELECT, ()
    if category_id is not None:
        query, values = query + " WHERE s.category_id = %s", (category_id,)
    return db.execute(query + " ORDER BY s.next_payment, s.id", values).fetchall()


@router.get("/subscriptions/{subscription_id}")
def get_subscription(subscription_id: int, db=Depends(get_db)):
    return find(db, subscription_id)


@router.post("/subscriptions", status_code=201)
def create_subscription(item: SubscriptionIn, db=Depends(get_db)):
    new_id = save(db, """
        INSERT INTO subscriptions (name, price, billing_cycle, next_payment, category_id, active)
        VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
    """, (item.name, item.price, item.billing_cycle, item.next_payment, item.category_id, item.active))
    return find(db, new_id)


@router.put("/subscriptions/{subscription_id}")
def update_subscription(subscription_id: int, item: SubscriptionIn, db=Depends(get_db)):
    save(db, """
        UPDATE subscriptions
        SET name = %s, price = %s, billing_cycle = %s, next_payment = %s, category_id = %s, active = %s
        WHERE id = %s RETURNING id
    """, (item.name, item.price, item.billing_cycle, item.next_payment, item.category_id,
          item.active, subscription_id))
    return find(db, subscription_id)


@router.delete("/subscriptions/{subscription_id}", status_code=204)
def delete_subscription(subscription_id: int, db=Depends(get_db)):
    deleted = db.execute("DELETE FROM subscriptions WHERE id = %s", (subscription_id,)).rowcount
    if not deleted:
        raise HTTPException(404, "Subscription not found")


@router.get("/summary")
def summary(db=Depends(get_db)):
    """Cost of all active subscriptions, with yearly prices divided into months."""
    return db.execute("""
        SELECT COUNT(*) AS active_count,
               COALESCE(ROUND(SUM(CASE WHEN billing_cycle = 'yearly' THEN price / 12
                                       ELSE price END), 2), 0)::float8 AS monthly_total,
               COALESCE(ROUND(SUM(CASE WHEN billing_cycle = 'yearly' THEN price
                                       ELSE price * 12 END), 2), 0)::float8 AS yearly_total
        FROM subscriptions
        WHERE active
    """).fetchone()
