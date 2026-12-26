CREATE TABLE stock (
    item TEXT PRIMARY KEY,
    quantity INT NOT NULL
    );

INSERT INTO stock VALUES ('pizza', 10000), ('burger', 10000), ('fries', 10000),('coke',0);

CREATE TABLE payments (
    order_id   TEXT PRIMARY KEY,
    amount     NUMERIC NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);