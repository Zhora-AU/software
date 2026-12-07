import psycopg2

connection = None
cursor = None
try:
    connection = psycopg2.connect(
        host="localhost",
        port="5435",
        user="postgres",
        password="student",
        database="student_task"
    )

    cursor = connection.cursor()
    cursor.execute("SELECT name, category FROM products ORDER BY id LIMIT 5;")

    for name, category in cursor.fetchall():
        print(f"{name} - {category}")

    print("SQL-запрос выполнен успешно!")

except Exception as error:
    print(f"Ошибка при подключении: {error}")

finally:
    if cursor is not None:
        cursor.close()
    if connection is not None:
        connection.close()
