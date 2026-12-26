from fastapi import APIRouter, Depends, HTTPException, Query

from app.db import get_db

router = APIRouter(prefix="/api", tags=["payments"])

# How far next_payment moves after a payment, for each billing cycle
NEXT_PERIOD = {"monthly": "1 month", "yearly": "1 year"}


@router.post("/subscriptions/{subscription_id}/pay", status_code=201)
def pay(subscription_id: int, db=Depends(get_db)):
    """Record a payment at the current price and move next_payment one period forward."""
    subscription = db.execute(
        "SELECT name, price, billing_cycle, active FROM subscriptions WHERE id = %s FOR UPDATE",
        (subscription_id,),
    ).fetchone()
    if subscription is None:
        raise HTTPException(404, "Subscription not found")
    if not subscription["active"]:
        raise HTTPException(409, "Subscription is not active")

    payment = db.execute("""
        INSERT INTO payments (subscription_id, amount) VALUES (%s, %s)
        RETURNING id, subscription_id, amount::float8 AS amount, paid_on
    """, (subscription_id, subscription["price"])).fetchone()
    next_payment = db.execute("""
        UPDATE subscriptions SET next_payment = (next_payment + %s::interval)::date
        WHERE id = %s RETURNING next_payment
    """, (NEXT_PERIOD[subscription["billing_cycle"]], subscription_id)).fetchone()["next_payment"]
    return {**payment, "subscription": subscription["name"], "next_payment": next_payment}


@router.get("/payments")
def list_payments(subscription_id: int | None = None, db=Depends(get_db)):
    """Payment history, newest first, optionally for one subscription."""
    query = """
        SELECT p.id, p.subscription_id, s.name AS subscription, p.amount::float8 AS amount, p.paid_on
        FROM payments p
        JOIN subscriptions s ON s.id = p.subscription_id
    """
    values = ()
    if subscription_id is not None:
        query, values = query + " WHERE p.subscription_id = %s", (subscription_id,)
    return db.execute(query + " ORDER BY p.paid_on DESC, p.id DESC", values).fetchall()


@router.get("/upcoming")
def upcoming(days: int = Query(30, ge=1, le=365), db=Depends(get_db)):
    """Active subscriptions due within `days` days, including overdue ones."""
    return db.execute("""
        SELECT s.id, s.name, s.price::float8 AS price, s.billing_cycle, s.next_payment,
               c.name AS category, s.next_payment < CURRENT_DATE AS overdue
        FROM subscriptions s
        LEFT JOIN categories c ON c.id = s.category_id
        WHERE s.active AND s.next_payment <= CURRENT_DATE + %s
        ORDER BY s.next_payment, s.id
    """, (days,)).fetchall()


@router.get("/spending-by-category")
def spending_by_category(db=Depends(get_db)):
    """Monthly cost of active subscriptions per category (yearly prices divided by 12)."""
    return db.execute("""
        SELECT COALESCE(c.name, 'No category') AS category,
               ROUND(SUM(CASE WHEN s.billing_cycle = 'yearly' THEN s.price / 12
                              ELSE s.price END), 2)::float8 AS monthly_cost
        FROM subscriptions s
        LEFT JOIN categories c ON c.id = s.category_id
        WHERE s.active
        GROUP BY COALESCE(c.name, 'No category')
        ORDER BY monthly_cost DESC, category
    """).fetchall()
