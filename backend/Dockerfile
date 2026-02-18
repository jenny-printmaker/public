FROM python:3.11

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# ★★★ ここを修正 ★★★
# 巨大な texlive 関連は全て削除し、
# 代わりにフォント処理に必要な最小限のライブラリだけ入れます
RUN apt-get update && apt-get install -y \
    libpangocairo-1.0-0 \
    libharfbuzz0b \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
# ▲▲▲ 修正ここまで ▲▲▲

WORKDIR /app

COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/
# matplotlibのキャッシュ削除は念のため残しておいてOK
RUN rm -rf /root/.cache/matplotlib

ENTRYPOINT ["/docker-entrypoint.sh"]