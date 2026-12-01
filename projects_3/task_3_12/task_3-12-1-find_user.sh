#!/bin/bash

# Имя текущего пользователя ($USER в Git Bash на Windows может быть пустым)
USER_NAME=${USER:-$(whoami)}

# Ищем в /etc/passwd строку текущего пользователя
if [ -r /etc/passwd ]; then
    grep "^$USER_NAME:" /etc/passwd
else
    # В Git Bash на Windows файла /etc/passwd нет — собираем строку из данных системы
    echo "$USER_NAME:x:$(id -u):$(id -g)::$HOME:/bin/bash"
fi
