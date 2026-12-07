import warnings

import psycopg2
import pandas as pd

# pandas ругается на подключение через psycopg2 вместо SQLAlchemy — для учебного скрипта это не важно
warnings.filterwarnings("ignore", category=UserWarning)

connection = None
try:
    # 1. Подключение к PostgreSQL-контейнеру
    connection = psycopg2.connect(
        host="localhost",
        port="5435",
        user="postgres",
        password="student",
        database="student_task"
    )
    print("✓ Подключение к базе данных установлено")

    # 2. JOIN prices + products, загрузка результата в DataFrame
    query = """
        SELECT
            p.id          AS product_id,
            p.name        AS product_name,
            p.category    AS category,
            pr.price      AS price,
            pr.created_at AS created_at
        FROM prices pr
        JOIN products p ON pr.product_id = p.id
        ORDER BY p.id, pr.price
    """
    df = pd.read_sql(query, connection)

    print(f"\nВсего записей о ценах: {len(df)}")
    print(f"Уникальных товаров:    {df['product_id'].nunique()}")
    print(f"Уникальных категорий:  {df['category'].nunique()}")
    print("\nПервые 10 строк:")
    print(df.head(10).to_string(index=False))

    # 3. Описательная статистика по цене
    print("\n=== Описательная статистика по цене ===")
    print(f"  Среднее (mean)       : {df['price'].mean():,.2f} руб.")
    print(f"  Медиана (median)     : {df['price'].median():,.2f} руб.")
    print(f"  Ст. отклонение (std) : {df['price'].std():,.2f} руб.")
    print(f"  Минимум (min)        : {df['price'].min():,.2f} руб.")
    print(f"  Максимум (max)       : {df['price'].max():,.2f} руб.")

    # 4. Квартили, IQR и товары дороже Q3
    q1 = df['price'].quantile(0.25)
    q2 = df['price'].quantile(0.50)
    q3 = df['price'].quantile(0.75)
    iqr = q3 - q1

    print("\n=== Квартили и межквартильный размах ===")
    print(f"  Q1 (25%)    : {q1:,.2f} руб.")
    print(f"  Q2 (50%)    : {q2:,.2f} руб.")
    print(f"  Q3 (75%)    : {q3:,.2f} руб.")
    print(f"  IQR (Q3-Q1) : {iqr:,.2f} руб.")

    above_q3 = (
        df[df['price'] > q3][['product_name', 'category', 'price']]
        .sort_values('price', ascending=False)
    )
    print(f"\n=== Товары с ценой выше Q3 ({len(above_q3)} записей) ===")
    print(above_q3.to_string(index=False))

    # 5. Статистика по категориям
    by_category = (
        df.groupby('category')['price']
        .agg(
            prices_count='count',
            mean_price='mean',
            median_price='median',
            std_price='std'
        )
        .round(2)
        .sort_values('mean_price', ascending=False)
    )
    print("\n=== Статистика по категориям (по убыванию средней цены) ===")
    print(by_category.to_string())

    # 6. Топ-5 товаров по разбросу цен
    spread = (
        df.groupby(['product_id', 'product_name'])['price']
        .agg(min_price='min', max_price='max')
        .reset_index()
    )
    spread['spread'] = spread['max_price'] - spread['min_price']
    top5 = spread.sort_values('spread', ascending=False).head(5)

    print("\n=== Топ-5 товаров по разбросу цен ===")
    print(top5.to_string(index=False))

except Exception as error:
    print(f"Ошибка при работе с базой данных: {error}")

finally:
    if connection is not None:
        connection.close()
