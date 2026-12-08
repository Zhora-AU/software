# -*- coding: utf-8 -*-
"""
task_7-16. Визуализация данных учебной базы (products / prices / suppliers).

Задание:
  1. Построить несколько графиков на основе данных БД.
  2. Выбрать подходящие типы графиков и обосновать выбор.
  3. Отразить на графиках статистические метрики (среднее, медиана, распределение).
  4. Сделать выводы по каждому графику.
  5. Найти аномалии в данных.

Запуск:  python task_7_data_analysis.py
Результат: student_charts.png (4 графика на одном холсте)
"""

import warnings

import matplotlib
matplotlib.use("Agg")  # сохранение в файл без интерактивного окна

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import psycopg2

# pandas предупреждает про psycopg2 вместо SQLAlchemy — для учебного скрипта это не важно
warnings.filterwarnings("ignore", category=UserWarning)

DB_CONFIG = {
    "host": "localhost",
    "port": 5435,
    "user": "postgres",
    "password": "student",
    "database": "student_task",
}


def rub(value):
    """Число в формате '12 345 ₽'."""
    return f"{value:,.0f}".replace(",", " ") + " ₽"


# ---------------------------------------------------------------------------
# БЛОК 1. Подключение и извлечение данных
# ---------------------------------------------------------------------------
try:
    connection = psycopg2.connect(**DB_CONFIG)
    print("✓ Подключение к базе данных установлено")
except Exception as error:
    print(f"Ошибка подключения: {error}")
    raise SystemExit

try:
    # Средняя/минимальная/максимальная цена и количество товаров по категориям
    df_categories = pd.read_sql("""
        SELECT
            p.category                       AS category,
            COUNT(DISTINCT p.id)             AS products_count,
            COUNT(pr.id)                     AS prices_count,
            ROUND(AVG(pr.price)::numeric, 2) AS avg_price,
            ROUND(MIN(pr.price)::numeric, 2) AS min_price,
            ROUND(MAX(pr.price)::numeric, 2) AS max_price
        FROM products p
        JOIN prices pr ON pr.product_id = p.id
        GROUP BY p.category
        ORDER BY avg_price DESC
    """, connection)

    # Все ценовые записи вместе с товаром и категорией
    df_prices = pd.read_sql("""
        SELECT
            p.id       AS product_id,
            p.name     AS product_name,
            p.category AS category,
            pr.price   AS price
        FROM prices pr
        JOIN products p ON p.id = pr.product_id
        ORDER BY p.id, pr.price
    """, connection)

    # Товары без цен (аномалия)
    df_no_prices = pd.read_sql("""
        SELECT p.id, p.name, p.category
        FROM products p
        LEFT JOIN prices pr ON pr.product_id = p.id
        WHERE pr.id IS NULL
        ORDER BY p.id
    """, connection)

    # Товары без поставщиков (аномалия)
    df_no_suppliers = pd.read_sql("""
        SELECT p.id, p.name, p.category
        FROM products p
        LEFT JOIN suppliers s ON s.product_id = p.id
        WHERE s.id IS NULL
        ORDER BY p.id
    """, connection)

    # Дубли цен: одинаковая цена у одного и того же товара
    df_duplicates = pd.read_sql("""
        SELECT product_id, price, COUNT(*) AS copies
        FROM prices
        GROUP BY product_id, price
        HAVING COUNT(*) > 1
        ORDER BY product_id
    """, connection)

    # Неположительные цены (аномалия)
    df_bad_prices = pd.read_sql("""
        SELECT id, product_id, price
        FROM prices
        WHERE price <= 0
        ORDER BY id
    """, connection)

    print(f"Категорий:                 {len(df_categories)}")
    print(f"Товаров:                   {df_prices['product_id'].nunique()}")
    print(f"Ценовых записей:           {len(df_prices)}")
except Exception as error:
    print(f"Ошибка при загрузке данных: {error}")
    raise SystemExit
finally:
    connection.close()
    print("✓ Соединение закрыто\n")

# Числовые колонки из PostgreSQL приходят как Decimal — приводим к float
for column in ("avg_price", "min_price", "max_price"):
    df_categories[column] = df_categories[column].astype(float)
df_prices["price"] = df_prices["price"].astype(float)

# ---------------------------------------------------------------------------
# БЛОК 2. Подготовка данных и статистических метрик
# ---------------------------------------------------------------------------
valid_prices = df_prices[df_prices["price"] > 0].copy()

# Средняя цена каждого товара → ценовые сегменты для круговой диаграммы
product_avg = (
    df_prices.groupby(["product_id", "product_name", "category"], as_index=False)["price"]
    .mean()
)

SEGMENTS = [
    ("Бюджет (< 1 000 ₽)", lambda v: v < 1000),
    ("Средний (1 000–20 000 ₽)", lambda v: 1000 <= v <= 20000),
    ("Премиум (> 20 000 ₽)", lambda v: v > 20000),
]
product_avg["segment"] = "Средний (1 000–20 000 ₽)"
for name, condition in SEGMENTS:
    product_avg.loc[product_avg["price"].apply(condition), "segment"] = name
seg_counts = (
    product_avg["segment"].value_counts()
    .reindex([name for name, _ in SEGMENTS])
    .fillna(0)
    .astype(int)
)

# Описательная статистика по всем ценовым записям
price_mean = df_prices["price"].mean()
price_median = df_prices["price"].median()
price_std = df_prices["price"].std()
price_min = df_prices["price"].min()
price_max = df_prices["price"].max()
q1 = df_prices["price"].quantile(0.25)
q3 = df_prices["price"].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr
outliers = df_prices[
    (df_prices["price"] < lower_bound) | (df_prices["price"] > upper_bound)
].sort_values("price", ascending=False)

# ---------------------------------------------------------------------------
# БЛОК 3. Построение графиков (сетка 2×2)
#
# Обоснование типов графиков:
#  1) Горизонтальные столбцы — сравнение средних цен по категориям; длинные
#     русские названия читаются по горизонтали без наклона.
#  2) Boxplot — сравнение распределений: медиана, квартили, разброс и выбросы
#     видны одновременно; логарифмическая шкала нужна, т.к. цены различаются
#     на порядки.
#  3) Круговая диаграмма — доли товаров в ценовых сегментах от целого (100 %).
#  4) Гистограмма — форма распределения всех цен; на неё нанесены среднее,
#     медиана и ключевые статистики.
# ---------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "DejaVu Sans",  # шрифт с поддержкой кириллицы
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
})

fig = plt.figure(figsize=(16, 11))
gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.26)
fig.suptitle("Анализ базы данных товаров: цены и категории",
             fontsize=16, fontweight="bold", y=0.98)

# ── ГРАФИК 1. Средняя цена по категориям (горизонтальные столбцы) ──────────
ax1 = fig.add_subplot(gs[0, 0])
cat_sorted = df_categories.sort_values("avg_price")
bars1 = ax1.barh(
    cat_sorted["category"],
    cat_sorted["avg_price"],
    color="#4a90d9",
    edgecolor="white",
    height=0.6,
)
for bar, value in zip(bars1, cat_sorted["avg_price"]):
    ax1.text(
        bar.get_width() + max(cat_sorted["avg_price"]) * 0.015,
        bar.get_y() + bar.get_height() / 2,
        rub(value),
        va="center", fontsize=9,
    )

overall_avg = df_categories["avg_price"].mean()
ax1.axvline(overall_avg, color="crimson", linestyle="--", linewidth=1.3,
            label=f"Среднее по категориям: {rub(overall_avg)}")
ax1.set_xlim(0, max(cat_sorted["avg_price"]) * 1.22)
ax1.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " "))
)
ax1.set_xlabel("Средняя цена, ₽")
ax1.set_title("Средняя цена по категориям", fontweight="bold", pad=10)
ax1.legend(fontsize=8, loc="lower right")

# ── ГРАФИК 2. Распределение цен по категориям (boxplot, лог. шкала) ────────
ax2 = fig.add_subplot(gs[0, 1])
cat_order = (
    valid_prices.groupby("category")["price"].median().sort_values().index.tolist()
)
box_data = [valid_prices.loc[valid_prices["category"] == c, "price"] for c in cat_order]
boxplot = ax2.boxplot(
    box_data,
    tick_labels=cat_order,
    patch_artist=True,
    widths=0.55,
    showfliers=True,
    medianprops={"color": "crimson", "linewidth": 2},
    flierprops={"marker": "o", "markersize": 4, "markerfacecolor": "#d9534f",
                "markeredgecolor": "white"},
)
palette = ["#7b68ee", "#4a90d9", "#2ecc71", "#f0ad4e", "#d9534f", "#5cb85c"]
for patch, color in zip(boxplot["boxes"], palette):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)
ax2.set_yscale("log")
ax2.yaxis.set_major_formatter(
    mticker.FuncFormatter(lambda y, _: f"{y:,.0f}".replace(",", " "))
)
ax2.set_ylabel("Цена, ₽ (логарифмическая шкала)")
ax2.set_title("Распределение цен по категориям", fontweight="bold", pad=10)
ax2.tick_params(axis="x", rotation=25, labelsize=9)
for label in ax2.get_xticklabels():
    label.set_ha("right")

# ── ГРАФИК 3. Доли товаров по ценовым сегментам (круговая) ─────────────────
ax3 = fig.add_subplot(gs[1, 0])
seg_colors = ["#2ecc71", "#4a90d9", "#d9534f"]
wedges, _, autotexts = ax3.pie(
    seg_counts.values,
    labels=None,
    autopct="%1.0f%%",
    colors=seg_colors,
    startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    pctdistance=0.72,
)
for autotext in autotexts:
    autotext.set_fontsize(10)
    autotext.set_fontweight("bold")
ax3.set_title("Доля товаров по ценовым сегментам", fontweight="bold", pad=10)
ax3.legend(
    wedges,
    [f"{name}: {count} тов." for name, count in seg_counts.items()],
    loc="lower center",
    bbox_to_anchor=(0.5, -0.18),
    fontsize=8,
    frameon=False,
)

# ── ГРАФИК 4. Распределение всех цен (гистограмма + метрики) ───────────────
ax4 = fig.add_subplot(gs[1, 1])
bins = np.logspace(
    np.log10(valid_prices["price"].min()),
    np.log10(valid_prices["price"].max()),
    30,
)
ax4.hist(valid_prices["price"], bins=bins, color="#f0ad4e", edgecolor="white")
ax4.set_xscale("log")
ax4.xaxis.set_major_formatter(
    mticker.FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " "))
)
ax4.axvline(price_median, color="crimson", linestyle="--", linewidth=1.5,
            label=f"Медиана: {rub(price_median)}")
ax4.axvline(price_mean, color="navy", linestyle=":", linewidth=1.5,
            label=f"Среднее: {rub(price_mean)}")
ax4.set_xlabel("Цена, ₽ (логарифмическая шкала)")
ax4.set_ylabel("Количество ценовых записей")
ax4.set_title("Распределение цен", fontweight="bold", pad=10)
ax4.legend(fontsize=8, loc="upper right")

stats_text = (
    f"Записей: {len(df_prices)}\n"
    f"Среднее: {rub(price_mean)}\n"
    f"Медиана: {rub(price_median)}\n"
    f"Ст. откл.: {rub(price_std)}\n"
    f"Мин.: {rub(price_min)}\n"
    f"Макс.: {rub(price_max)}\n"
    f"Q1: {rub(q1)}\n"
    f"Q3: {rub(q3)}\n"
    f"IQR: {rub(iqr)}"
)
ax4.text(
    0.03, 0.97, stats_text,
    transform=ax4.transAxes,
    va="top", ha="left", fontsize=8,
    bbox={"boxstyle": "round,pad=0.4", "facecolor": "lightyellow",
          "edgecolor": "lightgray", "alpha": 0.9},
)

# Подпись об аномалиях под всей фигурой
fig.text(
    0.5, 0.005,
    f"⚠ Аномалии: {len(df_no_prices)} товаров без цен, "
    f"{len(df_no_suppliers)} без поставщиков, "
    f"{len(df_duplicates)} дублей цен, "
    f"{len(outliers)} выбросов по правилу 1.5·IQR",
    ha="center", fontsize=9, color="#8b0000",
    bbox={"boxstyle": "round,pad=0.4", "facecolor": "#fff3f3",
          "edgecolor": "#d9534f"},
)

OUTPUT_FILE = "student_charts.png"
plt.savefig(OUTPUT_FILE, bbox_inches="tight", dpi=150)
print(f"✓ График сохранён: {OUTPUT_FILE}")

# ---------------------------------------------------------------------------
# БЛОК 4. Обоснование выбора графиков и выводы
# ---------------------------------------------------------------------------
print("\n" + "=" * 72)
print("ОБОСНОВАНИЕ ТИПОВ ГРАФИКОВ")
print("=" * 72)
print("1. Горизонтальные столбцы — сравнение средних цен по категориям;")
print("   длинные названия категорий читаются без наклона и не накладываются.")
print("2. Boxplot — сравнение распределений цен: видны медиана, квартили,")
print("   разброс и выбросы; лог. шкала нужна из-за разницы цен на порядки.")
print("3. Круговая диаграмма — доли товаров в ценовых сегментах от целого (100 %).")
print("4. Гистограмма — форма распределения всех цен; на неё нанесены среднее,")
print("   медиана, квартили и стандартное отклонение.")

print("\n" + "=" * 72)
print("ВЫВОДЫ ПО ГРАФИКАМ")
print("=" * 72)

top = df_categories.iloc[0]
bottom = df_categories.iloc[-1]
print(f"1. Самая дорогая категория — «{top['category']}» "
      f"({rub(top['avg_price'])} в среднем), самая дешёвая — "
      f"«{bottom['category']}» ({rub(bottom['avg_price'])}). "
      f"Средняя цена выше в {top['avg_price'] / bottom['avg_price']:.0f} раз.")

spread = df_categories.assign(
    spread=df_categories["max_price"] - df_categories["min_price"]
).sort_values("spread", ascending=False).iloc[0]
print(f"2. Самый широкий разброс цен — у категории «{spread['category']}»: "
      f"от {rub(spread['min_price'])} до {rub(spread['max_price'])} "
      f"(размах {rub(spread['spread'])}). Точки за «усами» — выбросы.")

largest_segment = seg_counts.idxmax()
print(f"3. Крупнейший сегмент — «{largest_segment}»: {seg_counts.max()} из "
      f"{len(product_avg)} товаров "
      f"({seg_counts.max() / len(product_avg) * 100:.0f} %).")

skew_direction = "вправо" if price_mean > price_median else "влево"
comparison = "выше" if price_mean > price_median else "ниже"
print(f"4. Распределение цен скошено {skew_direction}: среднее ({rub(price_mean)}) "
      f"{comparison} медианы ({rub(price_median)}). Это значит, что типичная "
      f"цена {'ниже' if price_mean > price_median else 'выше'} средней, а дорогие "
      f"товары заметно «тянут» среднее. Ст. отклонение — {rub(price_std)}.")

print("\n" + "=" * 72)
print("АНОМАЛИИ В ДАННЫХ")
print("=" * 72)
found = False
if len(df_no_prices):
    found = True
    print(f"• Товары без цен: {len(df_no_prices)}")
    print(df_no_prices.to_string(index=False))
else:
    print("• Товаров без цен не найдено.")
if len(df_no_suppliers):
    found = True
    print(f"• Товары без поставщиков: {len(df_no_suppliers)}")
    print(df_no_suppliers.to_string(index=False))
else:
    print("• Товаров без поставщиков не найдено.")
if len(df_duplicates):
    found = True
    print(f"• Дубли цен (одинаковая цена у одного товара): {len(df_duplicates)}")
    print(df_duplicates.to_string(index=False))
else:
    print("• Дублей цен не найдено.")
if len(df_bad_prices):
    found = True
    print(f"• Неположительные цены: {len(df_bad_prices)}")
    print(df_bad_prices.to_string(index=False))
else:
    print("• Неположительных цен не найдено.")
print(f"• Выбросов по правилу 1.5·IQR: {len(outliers)} "
      f"(значения выше {rub(upper_bound)}).")
if len(outliers):
    print("  Самые дорогие выбросы:")
    print(outliers.head(5)[["product_name", "category", "price"]].to_string(index=False))

if not found:
    print("\nКритических аномалий (пропусков, дублей, неположительных цен) "
          "не обнаружено; есть только статистические выбросы по цене.")
