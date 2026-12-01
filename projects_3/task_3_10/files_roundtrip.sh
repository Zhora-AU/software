#!/bin/bash

# Создаём 10 файлов
for i in $(seq 1 10); do
    touch "test${i}.txt"
    echo "Создан файл: test${i}.txt"
done

echo "---"

# Удаляем их в обратном порядке
i=10
while [ "$i" -ge 1 ]; do
    rm -f "test${i}.txt"
    echo "Удалён файл: test${i}.txt"
    i=$((i - 1))
done
