-- task_5-12, Задание 1: группировка products

-- Количество товаров по категориям
SELECT category, COUNT(*) AS products_count
FROM products
GROUP BY category;

-- То же, отсортировано по убыванию количества
SELECT category, COUNT(*) AS products_count
FROM products
GROUP BY category
ORDER BY products_count DESC;
