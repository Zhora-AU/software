#!/bin/bash

# Шапка таблицы
printf "%-14s %6s %6s %6s %6s\n" "Файл" "A" "T" "G" "C"

# Перебираем все FASTA-файлы в текущей папке
for file in *.fasta; do
    # Если файлов нет, шаблон останется как есть
    [ -e "$file" ] || continue

    # Пропускаем пустые файлы (0 байт)
    if [ ! -s "$file" ]; then
        echo "Пропущен пустой файл: $file"
        continue
    fi

    # Считаем нуклеотиды, игнорируя строки заголовков (начинаются с ">")
    A=$(grep -v '^>' "$file" | tr -cd 'Aa' | wc -c)
    T=$(grep -v '^>' "$file" | tr -cd 'Tt' | wc -c)
    G=$(grep -v '^>' "$file" | tr -cd 'Gg' | wc -c)
    C=$(grep -v '^>' "$file" | tr -cd 'Cc' | wc -c)

    printf "%-14s %6d %6d %6d %6d\n" "$file" "$A" "$T" "$G" "$C"
done
