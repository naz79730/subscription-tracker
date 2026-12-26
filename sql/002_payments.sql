CREATE TABLE IF NOT EXISTS payments (
    id              SERIAL PRIMARY KEY,
    subscription_id INTEGER NOT NULL REFERENCES subscriptions(id) ON DELETE CASCADE,
    amount          NUMERIC(10,2) NOT NULL CHECK (amount > 0),
    paid_on         DATE NOT NULL DEFAULT CURRENT_DATE
);
