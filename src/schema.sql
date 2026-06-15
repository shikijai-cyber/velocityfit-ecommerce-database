-- ============================================================
-- VelocityFit E-Commerce Database Schema (SQLite)
-- A fictional DTC sportswear brand
--
-- Design Principles:
--   - Normalised to Third Normal Form (3NF)
--   - All dates stored as TEXT in ISO 8601 format (YYYY-MM-DD),
--     the recommended approach for SQLite which lacks a native
--     DATE type. ISO 8601 strings support lexicographic sorting.
--   - Foreign key enforcement enabled via PRAGMA
--   - CHECK constraints enforce domain-level business rules
--   - Indexes on frequently queried foreign keys
-- ============================================================

PRAGMA foreign_keys = ON;

-- 1. Categories (independent lookup table)
CREATE TABLE Categories (
    category_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name   TEXT    NOT NULL UNIQUE,
    description     TEXT
);

-- 2. Products (each belongs to one Category, 1:N)
--    Total stock is a derived attribute, calculated by summing
--    Inventory.quantity across warehouses. Storing it here would
--    violate 3NF by introducing a transitive dependency.
CREATE TABLE Products (
    product_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id     INTEGER NOT NULL,
    product_name    TEXT    NOT NULL,
    description     TEXT,
    price           REAL    NOT NULL CHECK (price > 0),
    gender          TEXT    NOT NULL DEFAULT 'Unisex'
                           CHECK (gender IN ('Men', 'Women', 'Unisex')),
    size            TEXT,
    colour          TEXT,
    FOREIGN KEY (category_id) REFERENCES Categories(category_id)
);
CREATE INDEX idx_products_category ON Products(category_id);

-- 3. Customers (independent entity)
CREATE TABLE Customers (
    customer_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name        TEXT    NOT NULL,
    last_name         TEXT    NOT NULL,
    email             TEXT    NOT NULL UNIQUE,
    phone             TEXT,
    date_of_birth     TEXT,
    registration_date TEXT    NOT NULL,
    city              TEXT,
    country           TEXT
);

-- 4. Warehouses (independent entity)
CREATE TABLE Warehouses (
    warehouse_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    warehouse_name  TEXT    NOT NULL,
    city            TEXT    NOT NULL,
    country         TEXT    NOT NULL,
    capacity        INTEGER NOT NULL CHECK (capacity > 0)
);

-- 5. Inventory (bridge: Products M:N Warehouses)
CREATE TABLE Inventory (
    inventory_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id      INTEGER NOT NULL,
    warehouse_id    INTEGER NOT NULL,
    quantity        INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    FOREIGN KEY (product_id)   REFERENCES Products(product_id),
    FOREIGN KEY (warehouse_id) REFERENCES Warehouses(warehouse_id),
    UNIQUE (product_id, warehouse_id)
);
CREATE INDEX idx_inventory_product   ON Inventory(product_id);
CREATE INDEX idx_inventory_warehouse ON Inventory(warehouse_id);

-- 6. Promotions (independent entity, end_date > start_date enforced)
CREATE TABLE Promotions (
    promotion_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    promotion_code      TEXT    NOT NULL UNIQUE,
    discount_percentage REAL    NOT NULL CHECK (discount_percentage > 0 AND discount_percentage <= 100),
    start_date          TEXT    NOT NULL,
    end_date            TEXT    NOT NULL,
    minimum_order_value REAL    DEFAULT 0 CHECK (minimum_order_value >= 0),
    CHECK (end_date > start_date)
);

-- 7. Orders (links Customer, Warehouse, optionally Promotion)
CREATE TABLE Orders (
    order_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL,
    promotion_id    INTEGER,
    warehouse_id    INTEGER NOT NULL,
    order_date      TEXT    NOT NULL,
    total_amount    REAL    NOT NULL CHECK (total_amount >= 0),
    status          TEXT    NOT NULL CHECK (status IN ('Pending', 'Shipped', 'Delivered', 'Cancelled', 'Returned')),
    FOREIGN KEY (customer_id)  REFERENCES Customers(customer_id),
    FOREIGN KEY (promotion_id) REFERENCES Promotions(promotion_id),
    FOREIGN KEY (warehouse_id) REFERENCES Warehouses(warehouse_id)
);
CREATE INDEX idx_orders_customer  ON Orders(customer_id);
CREATE INDEX idx_orders_warehouse ON Orders(warehouse_id);
CREATE INDEX idx_orders_promotion ON Orders(promotion_id);
CREATE INDEX idx_orders_date      ON Orders(order_date);

-- 8. OrderItems (bridge: Orders M:N Products)
CREATE TABLE OrderItems (
    order_item_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER NOT NULL,
    product_id      INTEGER NOT NULL,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      REAL    NOT NULL CHECK (unit_price > 0),
    subtotal        REAL    NOT NULL CHECK (subtotal >= 0),
    FOREIGN KEY (order_id)   REFERENCES Orders(order_id),
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
);
CREATE INDEX idx_orderitems_order   ON OrderItems(order_id);
CREATE INDEX idx_orderitems_product ON OrderItems(product_id);

-- 9. Reviews (links Customer and Product)
--    UNIQUE constraint enforces one review per customer per product
--    at the database level, preventing duplicate reviews.
CREATE TABLE Reviews (
    review_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL,
    product_id      INTEGER NOT NULL,
    rating          INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review_text     TEXT,
    review_date     TEXT    NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id),
    FOREIGN KEY (product_id)  REFERENCES Products(product_id),
    UNIQUE (customer_id, product_id)
);
CREATE INDEX idx_reviews_customer ON Reviews(customer_id);
CREATE INDEX idx_reviews_product  ON Reviews(product_id);
