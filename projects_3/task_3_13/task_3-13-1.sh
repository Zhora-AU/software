#!/bin/bash

# Замена старого пути к базе данных на новый.
# В качестве разделителя используем "|", чтобы не экранировать слэши.
sed -i 's|/var/lib/mysql/data|/mnt/ssd/mysql|g' settings.php

echo "Замена выполнена. Результат:"
grep "db_data_path" settings.php
