#!/bin/bash

# Ищем в /etc/passwd строку текущего пользователя
if [ -r /etc/passwd ]; then
    grep "^$USER:" /etc/passwd
else
    echo "Файл /etc/passwd недоступен в этой системе (нет такого файла)."
fi
