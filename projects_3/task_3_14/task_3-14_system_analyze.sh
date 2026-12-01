#!/bin/bash

# Анализируем вывод df -h: имя файловой системы (1-й столбец)
# и процент заполнения (5-й столбец), пропуская строку заголовка.
#
# В обычном выводе df -h на Linux это именно $1 и $5.
# В Git Bash (Windows) имя ФС может содержать пробелы
# ("C:/Program Files/Git"), поэтому поля определяем надёжнее:
# процент — поле, оканчивающееся на "%", а имя ФС — всё левее него.
df -h | awk 'NR > 1 {
    pct = ""
    pct_idx = 0
    for (i = 2; i <= NF; i++) {
        if ($i ~ /%$/) { pct = $i; pct_idx = i; break }
    }
    if (pct_idx == 0) next

    fs = $1
    for (i = 2; i <= pct_idx - 4; i++) fs = fs " " $i

    value = pct
    sub("%", "", value)

    if (value + 0 > 90) {
        printf "%-28s %5s  ВНИМАНИЕ: диск заполнен более чем на 90%%!\n", fs, pct
    } else {
        printf "%-28s %5s\n", fs, pct
    }
}'
