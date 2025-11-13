-- Simple schema for orders table (Postgres)
CREATE TABLE IF NOT EXISTS orders (
    invoice_no TEXT,
    stock_code TEXT,
    description TEXT,
    quantity INTEGER,
    unit_price NUMERIC,
    total_amount NUMERIC,
    invoice_date TIMESTAMP
);
