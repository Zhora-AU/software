-- Задание 2: связанные таблицы products / prices / suppliers
-- PostgreSQL 15, база student_task

CREATE TABLE products (
    id       SERIAL PRIMARY KEY,
    name     VARCHAR(100) NOT NULL,
    category VARCHAR(50)
);

CREATE TABLE prices (
    id         SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    price      NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE suppliers (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    product_id INTEGER REFERENCES products(id)
);
