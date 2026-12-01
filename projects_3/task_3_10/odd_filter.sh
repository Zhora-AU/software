#!/bin/bash

for i in $(seq 1 20); do
    # Останавливаемся, если встретили 15
    if [ "$i" -eq 15 ]; then
        break
    fi

    # Чётные числа пропускаем
    if [ $((i % 2)) -eq 0 ]; then
        continue
    fi

    echo "$i"
done
