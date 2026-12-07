-- task_5-12, Задание 3: агрегаты по ценам для каждого товара

-- Количество цен
SELECT product_id, COUNT(*) AS prices_count
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- Средняя цена
SELECT product_id, AVG(price) AS avg_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- Минимальная цена
SELECT product_id, MIN(price) AS min_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- Максимальная цена
SELECT product_id, MAX(price) AS max_price
FROM prices
GROUP BY product_id
ORDER BY product_id;
