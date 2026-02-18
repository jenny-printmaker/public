<template>
    <div class="pdf-container">
      <div v-if="errorMessage" class="error">
        <div class="message-box">
          <h1>エラーが発生しました。以下の対処法をお試しください。</h1>
          <div class="line"></div>
          <ul>
            <li>
            <p>画像に図形やグラフが写っていないか確認する</p>
            </li>
            <li>
            <p>文章や画像の量を減らしてみる</p>
            </li>
            <li>
            <p>少し時間を置いてから再度試す</p>
            </li>
          </ul>
        </div>
      </div>
      <div v-else-if="!pdfUrl" class="loading">
        <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/logo_monotone.svg" class="monoicon">
        <div class="ring-loader"></div>
        <p>プリントを作成しています...</p>
        <p class="caution">30秒〜1分半ほどで出力されます。</p>
      </div>
  
      <iframe 
        v-else 
        :src="pdfUrl" 
        title="PDF Viewer"
        width="100%" 
        height="100%"
      ></iframe>
    </div>
  </template>
  
  <script setup>
    import { useHead } from '@unhead/vue'

// ページごとの設定値（動的に変えることも可能です）
const pageTitle = "プリント作成 - ぷりんとメーカー | 計算・文章題・英単語・一問一答プリントをAIが自動作成"
const pageDescription = "ぷりんとメーカーは、計算・文章題・英単語・一問一答プリントなどの基礎問題を自動で作成できる無料サービスです。問題の画像をアップロードするか、文章で指示するだけで、AIが類題を生成し、A4サイズのプリントのフォーマットで出力します。"
const pageUrl = "https://your-domain.com/tools/math" // 実際のURL
const imageUrl = "https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/ogp.png" // シェアされた時の画像URL

useHead({
  // 1. ブラウザのタブ名・検索結果のタイトル
  title: pageTitle,
  // タイトルテンプレート（例: ページ名 | サイト名）
  titleTemplate: (title) => title ? `${title} | ぷりんとメーカー` : 'ぷりんとメーカー',

  meta: [
    // 2. 検索結果の下に出る説明文（120文字程度推奨）
    { name: 'description', content: pageDescription },

    // --- 3. OGP設定（SNSでシェアされた時の見た目） ---
    { property: 'og:title', content: pageTitle },
    { property: 'og:description', content: pageDescription },
    { property: 'og:image', content: imageUrl },
    { property: 'og:url', content: pageUrl },
    { property: 'og:type', content: 'website' }, // 記事ページなら 'article'
    { property: 'og:site_name', content: 'ぷりんとメーカー' },
    { property: 'og:locale', content: 'ja_JP' },

    // --- 4. Twitter(X)カード設定 ---
    { name: 'twitter:card', content: 'summary_large_image' }, // 大きな画像で表示
    { name: 'twitter:title', content: pageTitle },
    { name: 'twitter:description', content: pageDescription },
    { name: 'twitter:image', content: imageUrl },

    // --- 5. 検索エンジンの制御（基本はindex, follow） ---
    // ※「検索されたくない」ページ（管理画面など）のみ 'noindex' にします
    { name: 'robots', content: 'noindex, follow' },
  ],

  link: [
    // 6. カノニカルURL（重複コンテンツ防止のための正規URL）
    { rel: 'canonical', href: pageUrl },
    // ファビコン（もしページごとに変えたい場合のみ）
    // { rel: 'icon', href: '/favicon.ico' }
  ]
})
  import { ref, onMounted } from 'vue';
  import { useRoute } from 'vue-router';
  
  const route = useRoute();
  const pdfUrl = ref('');
  const errorMessage = ref('');
  
  onMounted(() => {
    // URLの ?error=... からエラーメッセージを取得
    if (route.query.error) {
      errorMessage.value = decodeURIComponent(route.query.error);
      document.title = "エラー - ぷりんとメーカー | 計算・文章題・英単語・一問一答プリントを自動作成"
    } else {
      // URLの ?url=... からBlobのURLを取得
      pdfUrl.value = route.query.url;
      document.title = "プリント作成 - ぷりんとメーカー | 計算・文章題・英単語・一問一答プリントを自動作成"
    }
  });
  </script>
  
  <style scoped>

.monoicon{
    position: fixed;
    right: -80px;
    top: 0px;
    opacity: 20%;
    width: 40%;
}

  h1{
    font-size: 20px;
    }

  ul{
    margin-top: 8px;
  }

  li{
    margin-left: 16px;
    font-size: 16px;
    line-height: 2em;
  }

  .line{
    height: 2px;
    background-color: var(--secondary);
    width: 100%;
    flex-shrink: 0;
}

  .pdf-container {
    width: 100vw;
    height: 100vh;
    margin: 0;
    overflow: hidden;
    background-color: var(--primary-background);
  }

  .caution{
    font-size: 16px;
    font-weight: 500;
  }

  iframe {
    border: none;
  }
  .loading {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 100%;
    font-size: 24px;
    font-weight: bold;
    color: var(--text);
    gap: 16px;
  }

  .error {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 100%;
    gap: 16px;
    padding: 32px;
  }

  .message-box{
    display: flex;
    flex-direction: column;
    background-color: var(--white);
    border: 2px solid var(--gray-light);
    border-radius: 8px;
    padding: 32px 48px;
    gap: 8px;
  }

  .error-icon {
    font-size: 64px;
  }

  .error-text {
    font-size: 24px;
    font-weight: bold;
    color: #d63031;
    text-align: center;
  }

  .ring-loader {
    width: 40px; height: 40px;
    border: 4px solid var(--gray-light);
    border-radius: 50%;
    position: relative;
  }
  .ring-loader::after {
      content: ''; position: absolute;
      top: -4px; left: -4px; 
      width: 40px; height: 40px;
      border: 4px solid transparent;
      border-top-color: var(--primary);
      border-radius: 50%;
      animation: ring-rotate 1s linear infinite;
  }
  @keyframes ring-rotate { to { transform: rotate(360deg); } }


  @media (max-width: 864px) {
    h1{
      font-size: 16px;
    }

    .monoicon{
    position: fixed;
    right: -40px;
    top: 0px;
    opacity: 20%;
    width: 60%;
}

p{
  font-size: 16px;
}

li{
  font-size: 14px;
}

.caution{
  font-size: 14px;
}

@media (max-width: 864px) {
  .error {
    padding: 16px 32px;
  }
  .message-box{
    padding: 16px;
  }

}

  }
  
  </style>