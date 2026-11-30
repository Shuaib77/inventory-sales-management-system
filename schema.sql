CREATE TABLE IF NOT EXISTS product(id INTEGER PRIMARY KEY,name TEXT NOT NULL UNIQUE,price_cents INTEGER NOT NULL CHECK(price_cents>=0),stock INTEGER NOT NULL CHECK(stock>=0));
CREATE TABLE IF NOT EXISTS customer(id INTEGER PRIMARY KEY,name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sale(id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL REFERENCES product(id),customer_id INTEGER NOT NULL REFERENCES customer(id),quantity INTEGER NOT NULL CHECK(quantity>0),unit_price_cents INTEGER NOT NULL CHECK(unit_price_cents>=0),created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS ix_sale_product ON sale(product_id);
CREATE INDEX IF NOT EXISTS ix_sale_customer ON sale(customer_id);
INSERT OR IGNORE INTO customer VALUES(1,'Walk-in customer');
