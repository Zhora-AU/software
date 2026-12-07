-- task_5-11, Задание 1: фильтрация products

-- 1. Категория «Электроника»
SELECT * FROM products WHERE category = 'Электроника';

-- 2. «Одежда», в названии есть «женские»
SELECT * FROM products WHERE category = 'Одежда' AND name LIKE '%женские%';

-- 3. «Продукты» или «Книги»
SELECT * FROM products WHERE category IN ('Продукты', 'Книги');

-- 4. Не «Бытовая техника»
SELECT * FROM products WHERE category <> 'Бытовая техника';

-- 5. Одна из категорий: «Электроника», «Одежда», «Книги»
SELECT * FROM products WHERE category IN ('Электроника', 'Одежда', 'Книги');

-- 6. (Электроника и в названии Samsung) ИЛИ Бытовая техника
SELECT * FROM products
WHERE (category = 'Электроника' AND name LIKE '%Samsung%')
   OR category = 'Бытовая техника';

-- 7. (Одна из категорий: Электроника, Одежда, Бытовая техника)
--    И id от 1 до 15 И название не содержит Samsung
--    ИЛИ категория «Книги»
SELECT * FROM products
WHERE (category IN ('Электроника', 'Одежда', 'Бытовая техника')
       AND id BETWEEN 1 AND 15
       AND name NOT LIKE '%Samsung%')
   OR category = 'Книги';
