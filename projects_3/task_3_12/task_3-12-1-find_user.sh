#!/bin/bash

# Имя текущего пользователя ($USER в Git Bash на Windows может быть пустым)
USER_NAME=${USER:-$(whoami)}

# Ищем в /etc/passwd строку текущего пользователя
if [ -r /etc/passwd ]; then
    grep "^$USER_NAME:" /etc/passwd
else
    echo "Файл /etc/passwd в этой системе отсутствует (Git Bash на Windows)."
    echo "Сведения о текущем пользователе (команда id):"
    id
fi
