-- task_5-15, Задание 1: JOIN products и prices с алиасами таблиц

SELECT p.name AS "название товара",
       pr.price AS "цена"
FROM products AS p
JOIN prices AS pr ON p.id = pr.product_id;
