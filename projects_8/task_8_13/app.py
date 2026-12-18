# -*- coding: utf-8 -*-
"""Flask-приложение task 8-13: интерактивный дашборд по таблице prices."""

# ── Импорты и серверный режим matplotlib ────────────────────────────────────
import matplotlib

matplotlib.use("Agg")  # Рисуем в память, без открытия окна графика

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from flask import Flask, jsonify, render_template, send_file  # noqa: E402
from io import BytesIO  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402

# Чтобы в подписях на графиках корректно отображалась кириллица
# и текст оставался читаемым после уменьшения картинки на странице
matplotlib.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.unicode_minus": False,
        "font.size": 12,
        "axes.titlesize": 15,
        "axes.labelsize": 12,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "legend.fontsize": 11,
    }
)

# ── Создание приложения и подключение к базе данных ──────────────────────────
app = Flask(__name__)

# Адрес БД в формате SQLAlchemy: драйвер + пользователь + пароль + host:port/БД.
# ENGINE создаём один раз: SQLAlchemy сам управляет пулом соединений.
ENGINE = create_engine(
    "postgresql+psycopg2://postgres:student@localhost:5435/student_task",
    pool_pre_ping=True,
)


def load_prices():
    """Читаем все цены из таблицы prices в DataFrame."""
    return pd.read_sql("SELECT price FROM prices", ENGINE)


# ── Главная страница ──────────────────────────────────────────────────────────
@app.route("/")
def index():
    """Отдаём HTML-шаблон дашборда."""
    return render_template("index.html")


# ── API статистики: /api/stat/mean, /median, /total ───────────────────────────
# Не используем в URL слова count/stats/analytics и т.п. — их блокируют адблокеры.
@app.route("/api/stat/<metric>")
def get_stat(metric):
    """Считаем одну из метрик и возвращаем JSON {label, value}."""
    try:
        df = load_prices()

        if metric == "mean":
            value = f"{df['price'].mean():.2f}"
            label = "Средняя цена"
        elif metric == "median":
            value = f"{df['price'].median():.2f}"
            label = "Медианная цена"
        elif metric == "total":
            value = f"{int(df['price'].count())}"
            label = "Количество цен"
        else:
            return jsonify({"error": "Неизвестная метрика"}), 400

        return jsonify({"label": label, "value": value})
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR в /api/stat/{metric}: {exc}")
        return jsonify({"error": str(exc)}), 500


# ── API графиков: /api/chart/histogram, /api/chart/categories ──────────────────
@app.route("/api/chart/<kind>")
def get_chart(kind):
    """Строим график matplotlib и отдаём его как PNG-поток."""
    fig = None
    try:
        if kind == "histogram":
            # Гистограмма всех цен + вертикальная линия медианы.
            # Медиана совпадает с кнопкой «Медиана».
            df = load_prices()
            prices = df["price"].astype(float)
            median = prices.median()

            fig, ax = plt.subplots(figsize=(8, 5))
            ax.hist(
                prices,
                bins=20,
                color="#4C72B0",
                edgecolor="white",
                linewidth=1.0,
            )
            ax.axvline(
                median,
                color="#E63946",
                linestyle="--",
                linewidth=2,
                label=f"Медиана: {median:.2f}",
            )
            ax.set_title("Распределение цен", fontweight="bold")
            ax.set_xlabel("Цена, ₽")
            ax.set_ylabel("Количество записей")
            ax.grid(axis="y", alpha=0.25)
            ax.legend()

        elif kind == "categories":
            # Средняя цена по категориям + линия общего среднего.
            # Общее среднее считается по всем ценам и совпадает с кнопкой «Среднее».
            df = pd.read_sql(
                """
                SELECT p.category AS category,
                       ROUND(AVG(pr.price)::numeric, 2) AS avg_price
                FROM prices pr
                JOIN products p ON p.id = pr.product_id
                GROUP BY p.category
                ORDER BY avg_price DESC
                """,
                ENGINE,
            )
            overall_mean = load_prices()["price"].mean()
            avg_prices = df["avg_price"].astype(float)

            fig, ax = plt.subplots(figsize=(8, 5))
            bars = ax.barh(
                df["category"],
                avg_prices,
                color="#2A9D8F",
                edgecolor="white",
                height=0.62,
            )
            ax.invert_yaxis()  # Самая дорогая категория — сверху
            ax.axvline(
                overall_mean,
                color="#E76F51",
                linestyle="--",
                linewidth=2,
                label=f"Среднее по всем: {overall_mean:.2f}",
            )

            # Подписи значений справа от столбцов
            offset = avg_prices.max() * 0.015 if len(avg_prices) else 0
            for bar, value in zip(bars, avg_prices):
                ax.text(
                    bar.get_width() + offset,
                    bar.get_y() + bar.get_height() / 2,
                    f"{value:.2f}",
                    va="center",
                    fontsize=9,
                )

            ax.set_xlim(0, avg_prices.max() * 1.18 if len(avg_prices) else 1)
            ax.set_title("Средняя цена по категориям", fontweight="bold")
            ax.set_xlabel("Средняя цена, ₽")
            ax.grid(axis="x", alpha=0.25)
            ax.legend(loc="lower right")

        else:
            return jsonify({"error": "Неизвестный тип графика"}), 400

        plt.tight_layout()

        # Сохраняем PNG в память (BytesIO), а не на диск
        buffer = BytesIO()
        fig.savefig(buffer, format="png", dpi=130, bbox_inches="tight")
        buffer.seek(0)
        return send_file(
            buffer,
            mimetype="image/png",
            download_name=f"{kind}.png",
        )
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR в /api/chart/{kind}: {exc}")
        return jsonify({"error": str(exc)}), 500
    finally:
        if fig is not None:
            plt.close(fig)  # Закрываем фигуру, чтобы не копить память


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
