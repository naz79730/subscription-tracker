CREATE TABLE IF NOT EXISTS categories (
    id   SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id            SERIAL PRIMARY KEY,
    name          TEXT NOT NULL,
    price         NUMERIC(10,2) NOT NULL CHECK (price > 0),
    billing_cycle TEXT NOT NULL CHECK (billing_cycle IN ('monthly', 'yearly')),
    next_payment  DATE NOT NULL,
    category_id   INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    active        BOOLEAN NOT NULL DEFAULT TRUE
);

INSERT INTO categories (name) VALUES ('Entertainment'), ('Education'), ('Health')
ON CONFLICT (name) DO NOTHING;
