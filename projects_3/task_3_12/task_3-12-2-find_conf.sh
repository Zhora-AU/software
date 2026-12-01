#!/bin/bash

# Список файлов .conf в /etc (без учёта регистра)
ls -l /etc | grep -iE '\.conf$'
