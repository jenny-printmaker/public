# Render.com デプロイ手順

このドキュメントでは、DjangoアプリケーションをRender.comにデプロイする手順を説明します。

## 前提条件

- GitHubアカウント
- Render.comアカウント
- このリポジトリがGitHubにプッシュされていること

## 1. データベースの準備

### オプションA: Render PostgreSQLを使用する場合

1. Render.comダッシュボードにログイン
2. **New +** をクリック → **PostgreSQL** を選択
3. 以下の設定を行います:
   - **Name**: `printmaker-db`（任意の名前）
   - **Database**: `printmaker`（任意の名前）
   - **User**: 自動生成
   - **Region**: アプリに近いリージョンを選択（例: `Oregon (US West)`）
   - **PostgreSQL Version**: 最新版を選択
   - **Plan**: 無料プランまたは有料プラン
4. **Create Database** をクリック

データベースが作成されると、**Connection String**（`DATABASE_URL`）が自動的に生成されます。この値は後で使用します。

### オプションB: AWS RDSを使用する場合

AWS RDSを使用する場合は、以下の設定が必要です。

#### 1-1. RDSインスタンスの設定確認

AWS RDSコンソールで以下を確認・設定してください:

- **エンドポイント**: RDSインスタンスのエンドポイント（例: `your-db.xxxxx.ap-northeast-1.rds.amazonaws.com`）
- **ポート**: 通常は `5432`
- **データベース名**: 作成済みのデータベース名
- **ユーザー名**: データベースユーザー名
- **パスワード**: データベースパスワード

#### 1-2. セキュリティグループの設定（重要）

RenderからRDSに接続するには、RDSのセキュリティグループでRenderのIPアドレスからの接続を許可する必要があります。

**方法1: RenderのIPアドレス範囲を許可（推奨）**

Renderは動的IPを使用するため、以下のIP範囲を許可する必要があります:

- RenderのIP範囲は公式ドキュメントを確認: [Render Outbound IPs](https://render.com/docs/static-outbound-ip-addresses)
- または、セキュリティグループで一時的に `0.0.0.0/0` を許可して接続を確認後、特定のIPに制限

**セキュリティグループ設定手順:**

1. AWS RDSコンソール → 対象のRDSインスタンスを選択
2. **Connectivity & security** タブ → **VPC security groups** をクリック
3. セキュリティグループを選択
4. **Inbound rules** タブ → **Edit inbound rules**
5. 以下のルールを追加:
   - **Type**: PostgreSQL
   - **Protocol**: TCP
   - **Port**: 5432
   - **Source**: `0.0.0.0/0`（本番環境では特定のIPに制限推奨）
6. **Save rules** をクリック

**方法2: VPC Peering（高度）**

よりセキュアな方法として、RenderとAWS間でVPC Peeringを設定することも可能です（有料プランが必要）。

#### 1-3. パブリックアクセスの設定

RDSインスタンスがパブリックアクセス可能になっていることを確認:

1. RDSコンソール → 対象のRDSインスタンスを選択
2. **Connectivity & security** タブ
3. **Publicly accessible** が **Yes** になっていることを確認
4. もし **No** の場合は、インスタンスを修正して有効化（再起動が必要）

#### 1-4. SSL接続の設定（推奨）

本番環境ではSSL接続を推奨します。RDSのSSL証明書をダウンロードして使用できます:

1. [AWS RDS SSL証明書](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.SSL.html) から証明書をダウンロード
2. 証明書ファイルをプロジェクトに追加（オプション）
3. 環境変数でSSL設定を有効化（後述）

## 2. Web Serviceの作成

1. Render.comダッシュボードで **New +** をクリック → **Web Service** を選択
2. GitHubアカウントを連携（初回のみ）
3. リポジトリを選択（`printmaker`）

### 基本設定

以下の設定を **Web Service作成画面** または **Settings** タブで行います:

#### 設定場所

1. **新規作成時**: Web Service作成画面の設定項目
2. **既存サービスの編集**: Renderダッシュボード → 対象のWeb Service → **Settings** タブ

#### 設定項目

- **Name**: `printmaker`（任意の名前）
- **Region**: データベースと同じリージョンを選択
- **Branch**: `main`（またはデプロイしたいブランチ）
- **Root Directory**: `backend`（重要！Djangoプロジェクトが`backend/`ディレクトリにあるため）
- **Runtime**: `Python 3`

#### コマンド設定

**Build Command**（ビルド時）:
```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```
- **実行タイミング**: デプロイの最初に実行
- **用途**: 依存関係のインストール、静的ファイルの収集
- **設定場所**: Settings → **Build & Deploy** セクション → **Build Command**

**Pre-Deploy Command**（デプロイ前）:
```bash
python manage.py migrate
```
- **実行タイミング**: ビルド完了後、新しいバージョンが公開される前
- **用途**: データベースマイグレーションなど、デプロイ前に実行すべきタスク
- **重要**: このコマンドが失敗するとデプロイがキャンセルされます（本番サイトを保護）
- **設定場所**: Settings → **Build & Deploy** セクション → **Pre-Deploy Command**

**Start Command**（アプリ起動時）:

**Python 3 Runtimeの場合:**
```bash
gunicorn project.wsgi:application --timeout 300
```
- **設定場所**: Settings → **Build & Deploy** セクション → **Start Command**

**Docker Runtimeの場合:**
```bash
gunicorn project.wsgi:application --timeout 300 --bind 0.0.0.0:$PORT
```
または、シェル形式を使用:
```bash
/bin/sh -c "gunicorn project.wsgi:application --timeout 300 --bind 0.0.0.0:\$PORT"
```
- **設定場所**: Settings → **Build & Deploy** セクション → **Docker Command**
- **重要**: Dockerを使用している場合、Start Commandは「**Docker Command**」として設定します
- **重要**: Renderは環境変数`PORT`を自動的に設定します（デフォルト: 10000）。必ず`--bind 0.0.0.0:$PORT`を指定してください
- `docker-entrypoint.sh`がこのコマンドを実行します

**実行タイミング**: ビルドとPre-Deployが成功した後
**用途**: Webサーバーの起動

#### コマンドの違い

| コマンド | 実行順序 | 実行タイミング | 主な用途 | 失敗時の動作 | 設定場所 |
|---------|---------|---------------|---------|-------------|---------|
| **Build Command** | 1番目 | デプロイ開始時 | 依存関係インストール、静的ファイル収集 | デプロイ失敗 | Build & Deploy → Build Command |
| **Pre-Deploy Command** | 2番目 | ビルド後、公開前 | データベースマイグレーション | デプロイキャンセル（本番保護） | Build & Deploy → Pre-Deploy Command |
| **Start Command**<br>（Python 3）<br>**Docker Command**<br>（Docker） | 3番目 | デプロイ完了後 | Webサーバー起動 | アプリ起動失敗 | Build & Deploy → Start Command<br>または<br>Build & Deploy → Docker Command |

**なぜマイグレーションをPre-Deployで実行するのか？**

- Pre-Deployは本番公開前に実行されるため、マイグレーションが失敗しても現在のサイトに影響しない
- Build Commandでマイグレーションを実行すると、ビルド中にデータベースエラーが発生する可能性がある
- Dockerイメージを使用する場合でも、Pre-Deployは実行される（Build Commandはスキップされる可能性がある）

### 環境変数の設定

**設定場所**: Renderダッシュボード → Web Service → **Environment** タブ

**Environment Variables** セクションで以下の環境変数を追加します。

> ⚠️ **セキュリティの重要事項**
>
> - **パスワード・APIキー・シークレットキー等の機密情報は、このドキュメントには絶対に記載しないでください**
> - 実際の値は Render の Environment タブで設定し、Git にはコミットしないでください
> - 万が一機密情報をコミットしてしまった場合は、該当キーのローテーション（再発行）を行ってください

---

## 📋 環境変数一覧（Render Backend）

### 必須の環境変数（全環境共通）

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `SECRET_KEY` | ✅ | Djangoの秘密鍵 | `python -c "import secrets; print(secrets.token_urlsafe(50))"` で生成した値を Render で設定 |
| `DEBUG` | ✅ | デバッグモード | `False`（本番環境では必ずFalse） |
| `ALLOWED_HOSTS` | ✅ | 許可するホスト名 | `your-app.onrender.com`（カンマ区切りで複数指定可能） |
| `CSRF_TRUSTED_ORIGINS` | ✅ | CSRF保護用の信頼できるオリジン | `https://your-app.onrender.com` |

---

### データベース接続設定

#### オプションA: Render PostgreSQLを使用する場合

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `DATABASE_URL` | ✅ | データベース接続URL | Render PostgreSQLダッシュボードの **Connection String** をコピーし、Render の Environment タブで設定（パスワード等を含むため、このドキュメントには記載しない） |

**注意**: Render PostgreSQLを使用する場合、`DATABASE_URL`のみ設定します。以下の`DB_*`変数は設定しません。

#### オプションB: AWS RDSを使用する場合

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `DB_NAME` | ✅ | データベース名 | `printmaker`（RDSで作成したDB名を Render で設定） |
| `DB_USER` | ✅ | データベースユーザー名 | （RDSのユーザー名を Render で設定） |
| `DB_PASSWORD` | ✅ | データベースパスワード | （RDSのパスワードを Render で設定。**このドキュメントには記載しない**） |
| `DB_HOST` | ✅ | RDSエンドポイント | `xxxxx.ap-northeast-1.rds.amazonaws.com`（RDSのエンドポイントを Render で設定） |
| `DB_PORT` | ✅ | データベースポート | `5432` |
| `DB_SSLMODE` | ⚠️ | SSL接続モード | `require`（推奨）、`prefer`、`disable` |

**注意**: AWS RDSを使用する場合、`DATABASE_URL`は設定しません。上記の個別環境変数のみ設定します。

**RDS用のSSL証明書を使用する場合（オプション・高度な設定）:**

| 変数名 | 必須 | 説明 |
|--------|:----:|------|
| `DB_SSL_CERT` | ❌ | SSL証明書ファイルのパス |
| `DB_SSL_KEY` | ❌ | SSLキーファイルのパス |
| `DB_SSL_ROOT_CERT` | ❌ | SSLルート証明書ファイルのパス |

---

### AWS S3設定（メディアファイル用）

S3を使用してメディアファイルを保存する場合に設定します:

| 変数名 | 必須 | 説明 | 設定方法 |
|--------|:----:|------|-----|
| `AWS_ACCESS_KEY_ID` | ✅ | AWSアクセスキーID | IAM で発行したアクセスキーID を Render の Environment タブで設定 |
| `AWS_SECRET_ACCESS_KEY` | ✅ | AWSシークレットアクセスキー | IAM で発行したシークレットキーを Render の Environment タブで設定（**絶対にこのドキュメントやGitに記載しない**） |
| `AWS_STORAGE_BUCKET_NAME` | ✅ | S3バケット名 | 使用するS3バケット名を Render で設定 |
| `AWS_S3_REGION_NAME` | ✅ | S3リージョン名 | `ap-northeast-1` など、バケットのリージョン |

**重要**: AWS認証情報は Render の Environment タブでのみ設定してください。機密情報をファイルに記載したり Git にコミットしたりしないでください。

---

### CORS設定（オプション）

フロントエンドアプリケーションからAPIにアクセスする場合に設定します:

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `CORS_ALLOWED_ORIGINS` | ❌ | 許可するCORSオリジン | `https://your-frontend-domain.com`（カンマ区切りで複数指定可能） |

**注意**: この設定がない場合、`DEBUG=True`の場合は全オリジンが許可されます。本番環境では必ず設定することを推奨します。

---

### 環境変数の設定方法

1. Renderダッシュボード → 対象のWeb Serviceを選択
2. **Environment** タブをクリック
3. **Environment Variables** セクションで以下の手順で追加:
   - **Key**: 変数名（例: `SECRET_KEY`）
   - **Value**: 変数の値
   - **Add** をクリック
4. すべての環境変数を追加したら、**Save Changes** をクリック
5. 保存後、新しいデプロイが自動的に開始されます

---

### 環境変数のチェックリスト

デプロイ前に以下のチェックリストで確認してください:

#### Django基本設定
- [ ] `SECRET_KEY` が設定されている（**必須** - 設定されていないとアプリが起動しません）
  - 本番環境では強力なランダム文字列を使用
  - 例: `python -c "import secrets; print(secrets.token_urlsafe(50))"` で生成可能
- [ ] `DEBUG` が `False` になっている（本番環境）
- [ ] `ALLOWED_HOSTS` にRenderのドメインが含まれている
- [ ] `CSRF_TRUSTED_ORIGINS` にRenderのURLが含まれている

#### データベース設定
- [ ] **Render PostgreSQLの場合**: `DATABASE_URL` が設定されている
- [ ] **AWS RDSの場合**: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` がすべて設定されている

#### AWS S3設定（使用する場合）
- [ ] `AWS_ACCESS_KEY_ID` が設定されている
- [ ] `AWS_SECRET_ACCESS_KEY` が設定されている
- [ ] `AWS_STORAGE_BUCKET_NAME` が設定されている
- [ ] `AWS_S3_REGION_NAME` が設定されている

#### CORS設定（フロントエンドがある場合）
- [ ] `CORS_ALLOWED_ORIGINS` にフロントエンドのURLが設定されている

### 環境変数の設定方法

1. **Key**: 変数名（例: `SECRET_KEY`）
2. **Value**: 変数の値
3. **Add** をクリック

## 3. デプロイの実行

1. すべての設定が完了したら、**Create Web Service** をクリック
2. Renderが自動的にビルドとデプロイを開始します
3. **Logs** タブでビルド・デプロイの進捗を確認できます

## 4. デプロイ後の確認

### 確認事項

1. **Build ログ**でエラーがないか確認
2. **Runtime ログ**でアプリケーションが正常に起動しているか確認
3. ブラウザで `https://your-app.onrender.com` にアクセスして動作確認

### よくある問題と解決方法

#### 0. `Application exited early` エラー

**原因**: アプリケーションが起動前に終了している

**考えられる原因と解決方法**:

1. **`SECRET_KEY` が設定されていない**
   - **確認**: Environment → `SECRET_KEY` が設定されているか確認
   - **解決**: `SECRET_KEY` 環境変数を追加（強力なランダム文字列を使用）
   - **エラーログ**: `ValueError: SECRET_KEY environment variable is not set` が表示される

2. **その他の必須環境変数が設定されていない**
   - **確認**: Environment タブで必須環境変数がすべて設定されているか確認
   - **解決**: 以下の環境変数を確認:
     - `SECRET_KEY` ✅
     - `DEBUG` ✅
     - `ALLOWED_HOSTS` ✅
     - `CSRF_TRUSTED_ORIGINS` ✅
     - データベース接続設定 ✅

3. **Start Command（またはDocker Command）が設定されていない**
   - **Python 3 Runtimeの場合**: Settings → **Build & Deploy** → **Start Command** が設定されているか確認
   - **Docker Runtimeの場合**: Settings → **Build & Deploy** → **Docker Command** が設定されているか確認
   - **解決**: 
     - Python 3: `gunicorn project.wsgi:application --timeout 300`
     - Docker: `gunicorn project.wsgi:application --timeout 300 --bind 0.0.0.0:$PORT` または `/bin/sh -c "gunicorn project.wsgi:application --timeout 300 --bind 0.0.0.0:\$PORT"`

4. **Dockerイメージを使用している場合**
   - **確認**: Dockerイメージが正しくビルドされているか確認（ログで確認）
   - **確認**: **Docker Command** に `gunicorn project.wsgi:application --timeout 300 --bind 0.0.0.0:$PORT` が設定されているか確認
   - **注意**: Dockerを使用する場合、Start Commandは「**Docker Command**」として設定します
   - **重要**: Renderは環境変数`PORT`を自動設定します。`--bind 0.0.0.0:$PORT`を必ず指定してください
   - **エラー**: "No open ports detected" エラーが出る場合、ポートが正しくバインドされていません

5. **ログの確認**
   - **Runtime Logs** タブで詳細なエラーメッセージを確認
   - エラーメッセージに基づいて対処

#### 1. `DisallowedHost` エラー

**原因**: `ALLOWED_HOSTS` にRenderのドメインが設定されていない

**解決方法**: 
- 環境変数 `ALLOWED_HOSTS` に `your-app.onrender.com` を追加
- Renderが自動生成するドメイン（`*.onrender.com`）を確認して設定

#### 2. `CSRF verification failed` エラー

**原因**: `CSRF_TRUSTED_ORIGINS` が設定されていない

**解決方法**: 
- 環境変数 `CSRF_TRUSTED_ORIGINS` に `https://your-app.onrender.com` を追加

#### 3. `gunicorn: command not found` エラー

**原因**: `requirements.txt` に `gunicorn` が含まれていない

**解決方法**: 
- `backend/requirements.txt` に `gunicorn==23.0.0` が含まれているか確認
- ビルドコマンドが正しく実行されているか確認

#### 4. 静的ファイルが表示されない

**原因**: `collectstatic` が実行されていない、またはWhiteNoiseが設定されていない

**解決方法**: 
- Build Commandに `python manage.py collectstatic --noinput` が含まれているか確認
- Settings → **Build & Deploy** → **Build Command** を確認
- `settings.py` で `whitenoise.middleware.WhiteNoiseMiddleware` が有効になっているか確認

#### 4-1. マイグレーションが実行されない

**原因**: Pre-Deploy Commandが設定されていない、または実行に失敗している

**解決方法**: 
- Settings → **Build & Deploy** → **Pre-Deploy Command** に `python manage.py migrate` が設定されているか確認
- Build Commandではなく、Pre-Deploy Commandでマイグレーションを実行する必要があります
- ログでPre-Deploy Commandのエラーを確認

#### 5. データベース接続エラー

**Render PostgreSQLを使用している場合:**

**原因**: `DATABASE_URL` が正しく設定されていない

**解決方法**: 
- RenderのPostgreSQLダッシュボードから **Connection String** をコピー
- Web Serviceの環境変数 `DATABASE_URL` に貼り付け
- データベースが同じリージョンにあることを確認

**AWS RDSを使用している場合:**

**原因**: RDSへの接続が許可されていない、または設定が間違っている

**解決方法**: 
1. **セキュリティグループの確認**:
   - RDSのセキュリティグループで、Renderからの接続（ポート5432）が許可されているか確認
   - 一時的に `0.0.0.0/0` を許可して接続テスト

2. **パブリックアクセスの確認**:
   - RDSインスタンスがパブリックアクセス可能になっているか確認
   - **Publicly accessible** が **Yes** になっている必要があります

3. **環境変数の確認**:
   - `DB_HOST`: RDSエンドポイントが正しいか確認（例: `your-db.xxxxx.ap-northeast-1.rds.amazonaws.com`）
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD` が正しいか確認
   - `DB_PORT` が `5432` になっているか確認

4. **ネットワーク接続の確認**:
   - Renderのログで接続エラーの詳細を確認
   - タイムアウトエラーの場合、セキュリティグループの設定を再確認
   - DNS解決エラーの場合、RDSエンドポイントが正しいか確認

5. **SSL接続の問題**:
   - `DB_SSLMODE` を `prefer` または `disable` に変更してテスト
   - 本番環境では `require` を推奨

## 5. カスタムドメインの設定（オプション）

1. Web Serviceの **Settings** タブに移動
2. **Custom Domains** セクションで **Add Custom Domain** をクリック
3. ドメイン名を入力
4. DNS設定を完了（Renderが提供するDNSレコードを設定）

## 6. コマンドの設定場所（まとめ）

### Renderダッシュボードでの設定手順

1. Renderダッシュボードにログイン
2. 対象のWeb Serviceを選択
3. **Settings** タブをクリック
4. **Build & Deploy** セクションを展開

以下の項目が表示されます:

- **Build Command**: 依存関係のインストール、静的ファイル収集
- **Pre-Deploy Command**: データベースマイグレーションなど（推奨）
- **Start Command**: Webサーバーの起動コマンド

### 設定の変更

- 各コマンドを編集して **Save Changes** をクリック
- 変更後、新しいデプロイが自動的に開始されます

### コマンドの確認

- **Logs** タブで各コマンドの実行ログを確認できます
- Build、Pre-Deploy、Startそれぞれのログが表示されます

## 7. 環境変数の管理

環境変数は以下の方法で管理できます:

- **Render Dashboard**: Web Serviceの **Environment** タブから追加・編集・削除
- **Secrets**: 機密情報（APIキーなど）はRenderの **Secrets** 機能を使用することも可能

## 8. ログの確認

### ログの確認方法

1. **Renderダッシュボードにログイン**
2. **対象のWeb Service（バックエンド）を選択**
3. **Logs** タブをクリック

### ログの種類

ログタブでは以下のログを確認できます:

#### Build Logs（ビルドログ）
- **表示内容**: Build Commandの実行結果
- **確認できること**: 依存関係のインストール、静的ファイル収集のエラー
- **確認タイミング**: デプロイ時

#### Pre-Deploy Logs（Pre-Deployログ）
- **表示内容**: Pre-Deploy Commandの実行結果
- **確認できること**: データベースマイグレーションのエラー
- **確認タイミング**: デプロイ時（Pre-Deploy Command実行後）

#### Runtime Logs（実行時ログ）⭐ 重要
- **表示内容**: アプリケーションが起動してからのログ
- **確認できること**: 
  - アプリケーションの起動エラー
  - APIリクエストの処理結果
  - Djangoのエラーメッセージ
  - 例外（Exception）の詳細
- **確認タイミング**: 常時（リアルタイム）

### Runtime Logsでのエラー確認方法

1. **Logs** タブを開く
2. **Runtime Logs** セクションを確認（または自動的に表示される）
3. エラーが発生した場合、以下のような情報が表示されます:
   - **エラーメッセージ**: `Traceback`, `Exception`, `Error`などのキーワード
   - **エラー発生箇所**: ファイル名と行番号
   - **スタックトレース**: エラーが発生した関数の呼び出し経路
   - **HTTPリクエスト情報**: リクエストのURL、メソッド、ステータスコード

### ログの検索とフィルタリング

- **リアルタイム表示**: 新しいログが自動的に追加されます
- **スクロール**: 過去のログも確認できます
- **検索**: ブラウザの検索機能（Cmd+F / Ctrl+F）で特定のキーワードを検索できます

### ログのダウンロード

- **Download logs** ボタンでログをテキストファイルとしてダウンロードできます
- 長時間実行されているサービスの場合、表示されるログには制限があるため、ダウンロードすることで全ログを確認できます

### よく確認するログ情報

**APIエラーの場合**:
```
Traceback (most recent call last):
  File "/app/api/views.py", line XXX, in aiprint
    ...
Exception: エラーメッセージ
```

**Djangoエラーの場合**:
```
Internal Server Error: /api/aiprint/
Traceback (most recent call last):
  ...
django.core.exceptions.ValidationError: ...
```

**データベースエラーの場合**:
```
django.db.utils.OperationalError: ...
psycopg2.OperationalError: ...
```

### デバッグのヒント

1. **エラーメッセージを読む**: エラーの種類（Exception, Error, Warning）を確認
2. **スタックトレースを追う**: どのファイルのどの行でエラーが発生したか確認
3. **最近の変更を確認**: 最近デプロイした変更が原因の可能性
4. **環境変数を確認**: 必要な環境変数が設定されているか確認
5. **一時的にDEBUG=Trueに設定**: 詳細なエラー情報を取得（本番環境では推奨しません）

## 9. スケーリング（有料プランのみ）

- **Settings** → **Manual Scaling** でインスタンス数を調整できます
- **Auto-scaling** を有効にして自動スケーリングを設定できます

## 参考リンク

- [Render.com 公式ドキュメント](https://render.com/docs)
- [Django on Render](https://render.com/docs/deploy-django)
- [PostgreSQL on Render](https://render.com/docs/databases)

## トラブルシューティング

問題が解決しない場合は、以下を確認してください:

1. **Build Logs**: ビルド時のエラーメッセージ
2. **Runtime Logs**: 実行時のエラーメッセージ
3. **Environment Variables**: すべての環境変数が正しく設定されているか
4. **Settings.py**: `DEBUG=False` で動作するかローカルで確認

問題が解決しない場合は、Renderのサポートに問い合わせるか、GitHubのIssuesで質問してください。

---

# Frontend（Vue.js）のデプロイ手順

このセクションでは、Vue.js + Viteで構築されたフロントエンドアプリケーションをRender.comにデプロイする手順を説明します。

## デプロイ方法の選択

Renderでは、フロントエンドを以下の2つの方法でデプロイできます：

1. **Static Site**（推奨）- ビルド済みの静的ファイルを配信（シンプルでコストが低い）
2. **Docker** - Nginxを使用したDockerイメージとしてデプロイ

このドキュメントでは、両方の方法を説明します。

---

## 方法1: Static Siteとしてデプロイ（推奨）

### 1. Static Siteの作成

1. Render.comダッシュボードで **New +** をクリック → **Static Site** を選択
2. GitHubアカウントを連携（初回のみ）
3. リポジトリを選択（`printmaker`）

### 2. 基本設定

- **Name**: `printmaker-frontend`（任意の名前）
- **Branch**: `main`（またはデプロイしたいブランチ）
- **Root Directory**: `frontend`（重要！フロントエンドプロジェクトが`frontend/`ディレクトリにあるため）
- **Build Command**: 
  ```bash
  npm install && npm run build
  ```
- **Publish Directory**: `dist`（Viteのビルド出力ディレクトリ）

### 3. 環境変数の設定

**Environment Variables** セクションで以下の環境変数を追加します（オプション）:

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `VITE_API_BASE_URL` | ❌ | バックエンドAPIのベースURL（将来的に使用可能） | `https://your-backend.onrender.com` |

**注意**: 
- 現在のコードではaxiosが`/api/`を直接使用しているため、環境変数の設定は不要です
- Renderのリダイレクト/リライトルールでAPIリクエストを転送します

### 4. リダイレクト/リライトルールの設定（重要！）

**Renderは`_redirects`ファイルをサポートしていません。** Renderダッシュボードで設定する必要があります。

#### 4-1. APIリクエストのリダイレクト

Static Site → **Redirects/Rewrites** タブで以下のルールを追加:

| フィールド | 値 |
|-----------|-----|
| **Source Path** | `/api/*` |
| **Destination** | `https://your-backend.onrender.com/api/*`（実際のバックエンドURLに置き換える） |
| **Action** | `Redirect` (301または302) |

これにより、`/api/*`へのすべてのリクエストがバックエンドに転送されます。

#### 4-2. SPAルーティングのリライト（必須！）

Vue RouterのHistory Modeを使用している場合、ページをリロードしたり直接URLにアクセスすると404エラーになります。これを防ぐために、すべてのリクエストを`index.html`にリライトする必要があります。

Static Site → **Redirects/Rewrites** タブで以下のルールを追加:

| フィールド | 値 |
|-----------|-----|
| **Source Path** | `/*` |
| **Destination** | `/index.html` |
| **Action** | `Rewrite` |

**注意**: 
- このルールは既存の静的ファイル（画像、CSS、JSなど）には適用されません
- Renderは自動的にファイルが存在するかチェックしてからルールを適用します
- `/pdf`などのルートにアクセスした場合、`index.html`が返され、Vue Routerがクライアント側でルーティングを処理します

#### 設定の優先順位

1. 既存の静的ファイルが存在する場合は、それが配信されます
2. APIリクエスト（`/api/*`）はバックエンドにリダイレクトされます
3. その他のすべてのリクエスト（`/*`）は`index.html`にリライトされます

### 5. リダイレクト/リライトルールの設定手順

1. Renderダッシュボード → Static Site → **Redirects/Rewrites** タブを開く
2. **Add Redirect/Rewrite** をクリック
3. 上記の2つのルールを追加（APIリダイレクト、SPAリライト）
4. **Save** をクリック

設定は即座に反映されます（CDN全体に適用）。

### 5. デプロイの実行

1. すべての設定が完了したら、**Create Static Site** をクリック
2. Renderが自動的にビルドとデプロイを開始します
3. **Logs** タブでビルド・デプロイの進捗を確認できます

---

## 方法2: Dockerとしてデプロイ

### 1. Web Serviceの作成

1. Render.comダッシュボードで **New +** をクリック → **Web Service** を選択
2. GitHubアカウントを連携（初回のみ）
3. リポジトリを選択（`printmaker`）

### 2. 基本設定

- **Name**: `printmaker-frontend`（任意の名前）
- **Region**: バックエンドと同じリージョンを選択
- **Branch**: `main`（またはデプロイしたいブランチ）
- **Root Directory**: `frontend`（重要！）
- **Runtime**: `Docker`（Dockerfileが自動検出されます）

### 3. Docker設定

**Docker Build Context Directory**: `frontend`（または空欄）

**Docker Command**: 空欄（DockerfileのCMDが使用されます）

**Pre-Deploy Command**: 不要

### 4. 環境変数の設定

**Environment Variables** セクションで以下の環境変数を追加します:

| 変数名 | 必須 | 説明 | 例 |
|--------|:----:|------|-----|
| `VITE_API_BASE_URL` | ✅ | バックエンドAPIのベースURL | `https://your-backend.onrender.com` |

**注意**: Dockerを使用する場合、環境変数はビルド時に埋め込まれるため、変更後は再ビルドが必要です。

### 5. Nginx設定のカスタマイズ（オプション）

APIリクエストをバックエンドに転送するために、Nginxの設定をカスタマイズできます。

`frontend/nginx.conf`ファイルを作成:

```nginx
server {
    listen 80;
    server_name _;
    root /usr/share/nginx/html;
    index index.html;

    # APIリクエストをバックエンドに転送
    location /api/ {
        proxy_pass https://your-backend.onrender.com/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 静的ファイルの配信
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

`frontend/Dockerfile`を更新:

```dockerfile
# ... 既存のコード ...

# Nginx設定をコピー
COPY nginx.conf /etc/nginx/conf.d/default.conf

# ... 既存のコード ...
```

### 6. デプロイの実行

1. すべての設定が完了したら、**Create Web Service** をクリック
2. Renderが自動的にビルドとデプロイを開始します
3. **Logs** タブでビルド・デプロイの進捗を確認できます

---

## Frontendデプロイ後の確認

### 確認事項

1. **Build ログ**でエラーがないか確認
2. **Runtime ログ**（Dockerの場合）でアプリケーションが正常に起動しているか確認
3. ブラウザでフロントエンドのURLにアクセスして動作確認
4. APIリクエストが正しくバックエンドに送信されているか確認（ブラウザの開発者ツールで確認）

### よくある問題と解決方法

#### 1. APIリクエストが404エラーになる

**原因**: API URLが正しく設定されていない

**解決方法**: 
- `VITE_API_BASE_URL`環境変数が正しく設定されているか確認
- ビルド後に環境変数を変更した場合、再ビルドが必要です
- Static Siteの場合、`_redirects`ファイルが正しく設定されているか確認

#### 2. CORSエラーが発生する

**原因**: バックエンドのCORS設定でフロントエンドのURLが許可されていない

**解決方法**: 
- バックエンドの`CORS_ALLOWED_ORIGINS`環境変数にフロントエンドのURLを追加
- 例: `https://your-frontend.onrender.com`

#### 3. ビルドが失敗する

**原因**: 依存関係のインストールエラーやビルドエラー

**解決方法**: 
- Build ログでエラーメッセージを確認
- `package.json`の依存関係が正しいか確認
- Node.jsのバージョンが`package.json`の`engines`と一致しているか確認

#### 4. ページをリロードすると404エラーになる（SPAの問題）

**原因**: Vue RouterのHistory Modeを使用している場合、サーバー側でルーティング設定が必要

**解決方法**: 
- **Render Static Siteの場合**: Renderダッシュボードでリライトルールを設定
  1. Static Site → **Redirects/Rewrites** タブ
  2. **Source Path**: `/*`
  3. **Destination**: `/index.html`
  4. **Action**: `Rewrite`
  5. **Save** をクリック
  
  **重要**: Renderは`_redirects`ファイルをサポートしていません。ダッシュボードで設定する必要があります。

- Docker（Nginx）の場合: `nginx.conf`に`try_files`ディレクティブを追加（上記の設定例を参照）

#### 4-1. `/pdf`ページが404エラーになる

**原因**: SPAのリライトルールが設定されていない

**解決方法**: 
- Renderダッシュボード → Static Site → **Redirects/Rewrites** タブで以下のルールを追加:
  - **Source Path**: `/*`
  - **Destination**: `/index.html`
  - **Action**: `Rewrite`
- この設定により、`/pdf`にアクセスした場合でも`index.html`が返され、Vue Routerがクライアント側でルーティングを処理します

---

## 推奨設定

### Static Site（推奨）

- **メリット**: シンプル、コストが低い、高速
- **デメリット**: 環境変数の変更時に再ビルドが必要

### Docker

- **メリット**: より柔軟な設定が可能、Nginxのカスタマイズが容易
- **デメリット**: 設定が複雑、コストが高い可能性

---

## 参考リンク

- [Render Static Sites](https://render.com/docs/static-sites)
- [Vite Environment Variables](https://vite.dev/guide/env-and-mode.html)
- [Vue Router History Mode](https://router.vuejs.org/guide/essentials/history-mode.html)
