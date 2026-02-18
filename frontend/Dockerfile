# --- ビルドステージ ---
# 1. Vue.jsのプロジェクトをビルドするための土台を用意
FROM node:20 AS build-stage

# 2. 作業ディレクトリを作成
WORKDIR /app

# 3. package.jsonを先にコピーして、依存ライブラリをインストール
COPY package*.json ./
RUN npm install

# 4. プロジェクトの全ファイルをコピー
COPY . .

# 5. プロジェクトをビルド（静的ファイルに変換）
RUN npm run build

# --- 本番ステージ ---
# 6. ビルドしたファイルを配信するためのNginxサーバーを用意
FROM nginx:stable-alpine AS production-stage

# 7. ビルドステージから、ビルド済みのファイルだけをコピー
COPY --from=build-stage /app/dist /usr/share/nginx/html

# 8. コンテナが起動したときにNginxを実行
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]