-- Synthetic store. Each request key is scoped to one shop.
CREATE TABLE orders (
    shop_id INTEGER NOT NULL,
    order_id INTEGER NOT NULL,
    request_key TEXT NOT NULL,
    body_digest TEXT NOT NULL,
    PRIMARY KEY (shop_id, order_id),
    UNIQUE (shop_id, request_key)
);

CREATE TABLE order_lines (
    shop_id INTEGER NOT NULL,
    order_id INTEGER NOT NULL,
    line_no INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    PRIMARY KEY (shop_id, order_id, line_no),
    FOREIGN KEY (shop_id, order_id) REFERENCES orders ON DELETE CASCADE
);

CREATE TABLE receipts (
    receipt_id INTEGER PRIMARY KEY,
    shop_id INTEGER NOT NULL,
    order_id INTEGER NOT NULL,
    UNIQUE (shop_id, order_id),
    FOREIGN KEY (shop_id, order_id) REFERENCES orders(shop_id, order_id) ON DELETE RESTRICT
);
