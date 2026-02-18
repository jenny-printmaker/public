# ぷりんとメーカー（Basic Drill Maker）

小中学生向けの学習プリントを、画像・PDFのアップロードや文章指示に応じて AI が類題を生成し、A4 サイズの PDF として出力する Web アプリケーションです。

## 技術スタック

| 役割       | 技術                         |
| ---------- | ---------------------------- |
| フロントエンド | Vue 3, Vite, Vue Router |
| バックエンド  | Django 5, Django REST Framework |
| AI         | Google Generative AI (Gemini) |
| ストレージ   | AWS S3（メディア・OGP 画像など） |
| PDF 生成   | ReportLab, Pillow             |
| データベース  | PostgreSQL（本番）             |

## ディレクトリ構成

```
printmaker/
├── backend/          # Django API
│   ├── api/          # アプリ: views, models, urls
│   └── project/      # 設定: settings, urls
├── frontend/         # Vue 3 SPA
│   └── src/
│       ├── views/    # ページコンポーネント
│       ├── components/
│       ├── stores/
│       └── router/
├── docs/             # ドキュメント
├── docker-compose.yml
├── RENDER_DEPLOY.md   # Render.com デプロイ手順
└── README.md
```

## 主な機能

- **プリント自動作成**: 画像/PDF アップロードまたはプロンプト入力 → AI が類題を生成 → PDF ダウンロード
- **問題数・段組み**: 問題数、縦1列・縦2列の指定
- **ひみつのことば**: 答えを並べ替えると特定の言葉が完成するオプション
- **使い方ページ**: `/about` で利用方法・生成例を表示

## 開発の動かし方

### バックエンド

```bash
cd backend
pip install -r requirements.txt
python manage.py runserver
```

### フロントエンド

```bash
cd frontend
npm install
npm run dev
```

### Docker で一括起動

```bash
docker-compose up
```

`.env` の設定が必要です。

## 主な API

- `POST /api/aiprint/`  
  画像・PDF とパラメータ（問題数、段組み、タイトル、ひみつのことばなど）を受け取り、生成 PDF を返します。

## ドキュメント

- **[RENDER_DEPLOY.md](./RENDER_DEPLOY.md)** … Render.com へのデプロイ手順（バックエンド・フロントエンド・DB 設定など）
