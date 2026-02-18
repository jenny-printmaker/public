#!/bin/bash
set -e

# Djangoのマイグレーションを実行（必要に応じて）
# python manage.py migrate --noinput

# サーバーを起動
exec "$@"

