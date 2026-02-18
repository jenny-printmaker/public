<template>
    <Header></Header>
    <div class="main">
      <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/logo_monotone.svg" class="monoicon">
        <div class="questions-area">
            <div class="content">
              <div class="content-wrapper">
              <div class="title-box">
                <h1>プリントを自動作成</h1>
                <p>問題の画像やPDFをアップロードするか、文章で指示するだけで、AIが類題を生成し、A4サイズのプリントのフォーマットで出力します。</p>
              </div>
              <div class="content-sub">
                <div class="h2-box">
                <h2>画像・PDF</h2>
                <div 
                      class="icon-help-wrapper"
                      @mouseenter="showModal('imagePdf')"
                      @mouseleave="hideModal('imagePdf')"
                    >
                      <Icon icon="material-symbols:help-outline" width="20" class="icon-help"/>
                      <div 
                        class="modal-container"
                        :class="{ 'modal-visible': visibleModals.imagePdf }"
                        @mouseenter="showModal('imagePdf')"
                        @mouseleave="visibleModals.imagePdf = false"
                      >
                        <div class="modal-content">
                          <h3>画像・PDF</h3>
                          <p>写っている問題の類題を作成できます。</p>
                          <a href="/about#image-pdf" target="_blank" class="modal-link">使い方を見る<Icon icon="formkit:arrowright" width="16"/></a>
                        </div>
                      </div>
                    </div>
                    </div>
                <input type="file" id="file-upload" class="file-input" @change="fileUpload" multiple accept="image/*,application/pdf">
                <div class="preview-area">
                  <div v-for="(item, index) in previewItems" :key="index" class="preview-item">
                      <img v-if="item.type === 'image'" :src="item.url" class="image-preview"                         alt="選択された画像のプレビュー">
                      <div v-else-if="item.type === 'pdf'" class="pdf-preview">
                        <Icon icon="mdi:file-pdf-box" width="48" class="pdf-icon"/>
                        <p class="pdf-filename">{{ item.filename }}</p>
                      </div>
                      <div class="close-button" @click="removeImage(index)">
                        <Icon icon="mi:close" width="20"/>
                      </div>
                  </div>
                  <label for="file-upload" class="file-label">
                    <div class="caution">
                      <div class="ok-ng">
                        <Icon icon="mdi:circle-double" width="22" class="ok"/>
                        <p>式と文章だけの問題</p>
                      </div>
                      <div class="ok-ng">
                        <Icon icon="material-symbols:close" width="22" class="ng"/>
                        <p>図やグラフ、筆算の問題</p>
                      </div>
                    </div>
                    <div class="upload-button">
                      <Icon icon="tabler:plus" width="24"/>
                      <p>ファイルをアップロード</p>
                    </div>
                  </label>
                </div>
              </div>
              <div class="content-sub">
                <div class="h2-box">
                    <h2>指示（プロンプト）</h2>
                    <div 
                      class="icon-help-wrapper"
                      @mouseenter="showModal('prompt')"
                      @mouseleave="hideModal('prompt')"
                    >
                      <Icon icon="material-symbols:help-outline" width="20" class="icon-help"/>
                      <div 
                        class="modal-container"
                        :class="{ 'modal-visible': visibleModals.prompt }"
                        @mouseenter="showModal('prompt')"
                        @mouseleave="visibleModals.prompt = false"
                      >
                        <div class="modal-content">
                          <h3>指示（プロンプト）</h3>
                          <p>指示（プロンプト）を入力することで、AIに指示を出すことができます。</p>
                          <a href="/about#example" target="_blank" class="modal-link">使い方を見る<Icon icon="formkit:arrowright" width="16"/></a>
                        </div>
                      </div>
                    </div>
                  </div>
                <textarea v-model="extraPrompt" class="prompt" placeholder="例）小5算数の速さの問題を作ってください。"></textarea>
              </div>
              <div class="content-sub-wrapper">
                <div class="content-sub n-of-q">
                  <div class="h2-box">
                    <h2>問題数</h2>
                    <div 
                      class="icon-help-wrapper"
                      @mouseenter="showModal('numberOfQuestions')"
                      @mouseleave="hideModal('numberOfQuestions')"
                    >
                      <Icon icon="material-symbols:help-outline" width="20" class="icon-help"/>
                      <div 
                        class="modal-container"
                        :class="{ 'modal-visible': visibleModals.numberOfQuestions }"
                        @mouseenter="showModal('numberOfQuestions')"
                        @mouseleave="visibleModals.numberOfQuestions = false"
                      >
                        <div class="modal-content">
                          <h3>問題数</h3>
                          <p>複数の種類の問題が含まれる場合、各種類ごとの問題数か、全体の合計の問題数を指定できます。</p>
                          <a href="/about#question-number" target="_blank" class="modal-link">使い方を見る<Icon icon="formkit:arrowright" width="16"/></a>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div class="number-of-questions-box">
                    <div class="number-of-questions-box-med">
                      <div class="number-of-questions-box-mini">
                      <input type="radio" id="total" value="total" v-model="countAnswer">
                      <label for="total" class="column">合計</label>
                      </div>
                      <div class="number-of-questions-box-mini">
                      <input type="radio" id="each" value="each" v-model="countAnswer">
                      <label for="each" class="column">各</label>
                      </div>
                    </div>
                    <div class="number-of-questions-box-med">
                    <input
                      class="number-of-questions"
                      type="text"
                      inputmode="numeric"
                      pattern="[0-9]*"
                      v-model="numberQuestionsInput"
                      @blur="validateNumberQuestions"
                    />
                    問
                    </div>
                  </div>
                </div>
                <div class="content-sub">
                  <h2>段組み</h2>
                  <div class="number-of-questions-box">
                    <div class="number-of-questions-box-med column-mode">
                      <div class="number-of-questions-box-mini">
                      <input type="radio" id="one_column" value="one_column" v-model="columnMode">
                      <label for="one_column" class="column">縦1列（5問/ページ）</label>
                      </div>
                      <div class="number-of-questions-box-mini">
                      <input type="radio" id="two_columns" value="two_columns" v-model="columnMode">
                      <label for="two_columns" class="column">縦2列（10問/ページ）</label>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="sidebar-sp">
              <div class="content-sub">
                <h2>プリントのタイトル</h2>
                <textarea v-model="title" class="title-text" maxlength="20" @keydown.enter.prevent></textarea> 
              </div>
              <div class="content-sub">
                <h2>ひみつのことば</h2>
                <input type="radio" id="no-sp" value="false" v-model="modeSecretword">
                <label for="no-sp">設定しない</label>
                <input type="radio" id="yes-sp" value="true" v-model="modeSecretword">
                <label for="yes-sp">設定する</label>
                <textarea v-model="secretWord" class="title-text" maxlength="20" @keydown.enter.prevent value="あいことば" :disabled="modeSecretword === 'false' || modeSecretword === false"></textarea>
              </div>
              <div class="content-sub">
                <h2>プリントの見本</h2>
                <router-link to="/about#example" target="_blank" class="example">
                    <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/math_thumbnail.png">
                </router-link>
              </div>
            </div>
              <p><span class="caution">※生成されたプリントは自由にお使いいただけますが、元となる画像・PDFや文章のアップロードは著作権法で認められた範囲で行ってください。</span>
                <span class="caution">※AIによる自動生成のため、解答に誤りが含まれる可能性があります。ご利用・配布の際は、必ずご自身で内容をご確認ください。</span></p>
            </div>
            
            </div>
            <SidebarToPrint @send-data-sidebar="renewValues" class="sidebar"></SidebarToPrint>
        </div>
        <BottomButtonToPrint @create-handout="createHandout" :image-urls="imageUrls" :preview-items="previewItems" :extra-prompt="extraPrompt"></BottomButtonToPrint>
        
    </div>
</template>

<script setup>

import { useHead } from '@unhead/vue'

// ページごとの設定値（動的に変えることも可能です）
const pageTitle = "ぷりんとメーカー | 小中学生のための学習プリントをAIで無料自動作成！計算・文章題などの反復練習に"
const pageDescription = "学習プリントをAIで無料自動作成！計算・文章題・英単語・一問一答などのプリントが無料で楽に作れます。PDFで即ダウンロード・印刷可能。小学生・中学生の過去問対策や苦手克服など、反復練習に最適です。楽しい「ひみつのことば」でやる気UP。学校や家庭学習はもちろん、塾での商用利用も可能です。"
const pageUrl = "https://basicdrillmaker.com/" // 実際のURL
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
    { name: 'robots', content: 'index, follow' },
  ],

  link: [
    // 6. カノニカルURL（重複コンテンツ防止のための正規URL）
    { rel: 'canonical', href: pageUrl },
    // ファビコン（もしページごとに変えたい場合のみ）
    // { rel: 'icon', href: '/favicon.ico' }
  ]
})


import { ref, onMounted, onUnmounted, computed, watch} from 'vue';
import { useRouter } from 'vue-router';
import { useDataStore } from '@/stores/dataStore'
import { Icon } from '@iconify/vue';
import axios from 'axios'
import api from '@/utils/api'

import QuestionListToPrint from '../components/QuestionListToPrint.vue'
import Header from '../components/Header.vue'
import SidebarToPrint from '../components/SidebarToPrint.vue'
import BottomButtonToPrint from '../components/BottomButtonToPrint.vue'

const countAnswer = ref("total");

const modeSecretword = ref(false);
const modeAnswer = ref("unite");
const title = ref("計算プリント");
const secretWord = ref("あいことば");

const numberQuestions = ref(5);
const numberQuestionsInput = ref("5"); // 入力用の文字列（入力中は0や空でもOK）
const extraPrompt = ref("");

// モーダルの表示状態管理（各モーダルIDに対応する表示状態を管理）
const visibleModals = ref({
  prompt: false,
  numberOfQuestions: false,
  imagePdf: false
});

const modalTimers = {};

// モーダルを表示
function showModal(modalId) {
  visibleModals.value[modalId] = true;
  clearModalTimer(modalId);
}

// モーダルを0.5秒後に非表示にする（アイコンから離した時のみ）
function hideModal(modalId) {
  clearModalTimer(modalId);
  modalTimers[modalId] = setTimeout(() => {
    visibleModals.value[modalId] = false;
  }, 300);
}

// タイマーをクリア
function clearModalTimer(modalId) {
  if (modalTimers[modalId]) {
    clearTimeout(modalTimers[modalId]);
    modalTimers[modalId] = null;
  }
}

// 問題数の入力値を1-40の範囲に制限（フォーカスが外れたときのみ検証）
function validateNumberQuestions(event) {
  // 文字列を数値に変換
  const num = parseInt(numberQuestionsInput.value, 10);
  // 入力中は0や空でもOK。フォーカスが外れたときのみ検証
  if (isNaN(num) || num === 0 || numberQuestionsInput.value === "" || numberQuestionsInput.value === null) {
    numberQuestions.value = 5;
    numberQuestionsInput.value = "5";
  } else if (num < 1) {
    numberQuestions.value = 1;
    numberQuestionsInput.value = "1";
  } else if (num > 40) {
    numberQuestions.value = 40;
    numberQuestionsInput.value = "40";
  } else {
    numberQuestions.value = num;
    numberQuestionsInput.value = String(num);
  }
}

// numberQuestionsInputが変更されたときに、numberQuestionsも更新（入力中は検証しない）
watch(numberQuestionsInput, (newValue) => {
  const num = parseInt(newValue, 10);
  if (!isNaN(num) && num >= 1 && num <= 40) {
    numberQuestions.value = num;
  }
  // 入力中は0や空でもOKなので、ここでは検証しない
});

const selectedFiles = ref([]); // 送信用のFileオブジェクト
const columnMode = ref("one_column");
// プレビュー用のアイテム配列（画像とPDFの両方に対応）
const previewItems = ref([]); // { type: 'image' | 'pdf', url: string, filename?: string }[]
const imageUrls = ref([]); // 後方互換性のため残す（BottomButtonToPrintで使用）

//ローディング中かどうか（trueにしておいて、処理が終わったらfalseに）
const loading = ref(true)
//エラーかどうか（falseにしておいて、エラーが来たらtrueに）
const error = ref(null)

const dataStore = useDataStore();
const receivedData = dataStore.temporaryData;


function renewValues(item) {
  modeSecretword.value = item.modeSecretword
  modeAnswer.value = item.modeAnswer
  title.value = item.title
  secretWord.value = item.secretWord
}

function fileUpload(event) {
  const files = Array.from(event.target.files);
  if (files.length === 0) return;

  // 画像ファイルとPDFファイルをフィルタリング
  const validFiles = files.filter(file => 
    file.type.startsWith('image/') || file.type === 'application/pdf'
  );

  // 1. 送信用ファイル配列に追加
  selectedFiles.value.push(...validFiles);

  // 2. プレビュー用アイテムを生成して配列に追加
  const newPreviewItems = validFiles.map(file => {
    if (file.type.startsWith('image/')) {
      // 画像ファイルの場合
      const url = URL.createObjectURL(file);
      imageUrls.value.push(url); // 後方互換性のため
      return {
        type: 'image',
        url: url,
        filename: file.name
      };
    } else if (file.type === 'application/pdf') {
      // PDFファイルの場合
      return {
        type: 'pdf',
        url: null, // PDFは直接表示しない
        filename: file.name
      };
    }
  });

  previewItems.value.push(...newPreviewItems);

  // 同じファイルを連続で選択してもイベントが発火するように入力をリセット
  event.target.value = '';
}

// ★ 画像・PDFを削除する関数
function removeImage(index) {
  const item = previewItems.value[index];
  
  // 画像の場合、メモリ解放：URLを無効化
  if (item && item.type === 'image' && item.url) {
    URL.revokeObjectURL(item.url);
    // imageUrlsからも削除（後方互換性のため）
    const urlIndex = imageUrls.value.indexOf(item.url);
    if (urlIndex !== -1) {
      imageUrls.value.splice(urlIndex, 1);
    }
  }

  // 配列から削除
  selectedFiles.value.splice(index, 1);
  previewItems.value.splice(index, 1);
}


const router = useRouter();

const createHandout = async (newWindow) => {
  try {
    loading.value = true;
    error.value = null;

    // ここに来た時点で newWindow が null の場合はポップアップがブロックされています
    if (!newWindow) {
      throw new Error('ポップアップがブロックされました。LINE内ブラウザの場合は「Safariで開く」をお試しください。')
    }

    // 1. 辞書 (FormData) を用意する
    const formData = new FormData();

    selectedFiles.value.forEach((file) => {
        formData.append('images', file);
    });

    // apiインスタンスを使用（バックエンドに直接リクエスト）
    const response = await api.post('/aiprint/', formData, {
        params: {
            num_of_q: numberQuestions.value,
            columnMode: columnMode.value,
            secretWord: secretWord.value,
            title: title.value,
            modeSecretword: modeSecretword.value,
            extraPrompt: extraPrompt.value,
            countAnswer: countAnswer.value,
        },
        responseType: 'blob',
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    const blob = new Blob([response.data], { type: 'application/pdf' });
    const url = window.URL.createObjectURL(blob);

    // ★ 4. 【料理を運ぶ】開いておいたウィンドウのURLを、
    // Blob URLをクエリパラメータに含めたURLに差し替える
    if (newWindow) {
      const fullUrl = router.resolve({ 
        name: 'PdfViewer', 
        query: { url: url } 
      }).href;
      
      newWindow.location.href = fullUrl;
    }
      
  } catch (err) {
      error.value = `接続エラー: ${err.message}`;
      console.error('Error fetching questions:', err);
      
      // エラーレスポンスからメッセージを取得
      let errorMessage = 'エラーが起きました';
      if (err.response) {
        // レスポンスがある場合（サーバーエラーなど）
        if (err.response.data instanceof Blob) {
          // Blobとして返されたエラーレスポンスを読み取る
          try {
            const text = await err.response.data.text();
            const errorData = JSON.parse(text);
            errorMessage = errorData.error || errorData.detail || errorMessage;
          } catch (e) {
            // JSONパースに失敗した場合はデフォルトメッセージを使用
          }
        } else if (typeof err.response.data === 'object') {
          errorMessage = err.response.data.error || err.response.data.detail || errorMessage;
        }
      }
      
      // ★ 5. エラーが起きたら、PdfViewerにエラーメッセージを表示
      if (newWindow) {
        const errorUrl = router.resolve({ 
          name: 'PdfViewer', 
          query: { error: encodeURIComponent(errorMessage) } 
        }).href;
        newWindow.location.href = errorUrl;
      }

    } finally {
      loading.value = false;
    }
}

// コンポーネントがアンマウントされたときにタイマーをクリーンアップ
onUnmounted(() => {
  Object.keys(modalTimers).forEach(modalId => {
    clearModalTimer(modalId);
  });
})

</script>

<style scoped>
.sidebar {
  position: relative;
  z-index: 2;      
}

.monoicon{
    position: fixed;
    z-index: -10;
    right: -80px;
    top: 0px;
    opacity: 20%;
    width: 40%;
}

h2{
  font-size: 18px;
}

.h2-box{
  display: flex;
  flex-direction: row;
  align-items: center;
  position: relative;
}

.icon-help-wrapper{
  position: relative;
  display: flex;
  flex-direction: row;
  align-items: center;
  margin-left: 4px;
}

.icon-help{
  color: var(--primary);
  cursor: pointer;
}

.modal-container{
  position: absolute;
  bottom: calc(100% + 12px);
  left: 0;
  opacity: 0;
  visibility: hidden;
  transition: opacity 0.2s ease, visibility 0.2s ease;
  z-index: 1000;
  width: fit-content;
  padding-top: 8px;
  pointer-events: none;
}

.modal-container.modal-visible{
  opacity: 1;
  visibility: visible;
  pointer-events: auto;
}

.modal-content{
  display: flex;
  flex-direction: column;
  gap: 8px;
  background-color: var(--white);
  box-shadow: var(--shadow-small);
  border-radius: 4px;
  padding: 16px;
  border: 1px solid var(--gray-light);
  width: 280px;
  white-space: normal;
  word-wrap: break-word;
}

.column{
  font-size: 16px;
}

.main{
    display: flex;
    flex-direction: column;
    height: 100lvh;
    width: 100vw;
    overflow-x: visible;
    overflow-y: scroll;
}

.prompt{
  height: 6.4em;
  font-size: var(--font-medium);
}

.prompt::placeholder{
  color: var(--gray-dark);
  opacity: 60%;
}


.questions-area{
    display: flex;
    flex: 1;
    overflow-x: visible;
    overflow-y: hidden;
    position: relative;
}

.content{
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    flex: 1;
    min-width: 0;
    overflow-y: auto;
    padding: 96px 32px 32px 32px;
    overflow-x: visible;
    position: relative;
    z-index: 1;
}

.content-wrapper{
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.content-sub{
  display: flex;
  flex-grow: 0;
  flex-shrink: 0;
  gap: 8px;
  flex-direction: column;
  justify-content: flex-start;
  height: fit-content;
  flex: 2;
}

.content-sub-wrapper{
  display: flex;
  gap: 32px;
}

/* モバイルSafari等で表示されるネイティブの「ファイルを選択」ボタンを隠す */
.file-input{
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}



.file-label{
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 24px;
    background-color: var(--white);
    width: 300px;
    height: 180px;
    color: var(--primary);
    border: 2px dashed var(--primary);
    border-radius: 4px;
    gap: 16px;
}

.caution{
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.caution p {
  color: var(--text)
}

.ok-ng{
  display: flex;
  gap: 4px;
}


.ok{
  color: var(--primary)
}

.ng{
  color: var(--secondary)
}

.title-box{
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.upload-button{
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  border: 1px solid var(--primary);
  box-shadow: var(--shadow-small);
  border-radius: 4px;
  padding: 12px;
  gap: 4px;
  font-size: 16px;
  font-weight: var(--weight-superbold);
  cursor: pointer;
}

.upload-button:hover{
  opacity: 0.5;
}

.preview-area{
  display: flex;
  flex-direction: row;
  justify-content: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.preview-item{
  display: flex;
  justify-content: center;
  align-items: center;
  width: 300px;
  height: 180px;
  overflow: hidden;
  background-color: var(--white);
  border: 2px solid var(--gray-light);
  border-radius: 4px;
  position: relative;
}

.image-preview{
  max-width: 100%;
  max-height: 100%;
}

.pdf-preview{
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  width: 100%;
  height: 100%;
  padding: 16px;
  gap: 8px;
}

.pdf-icon{
  color: var(--secondary);
}

.pdf-filename{
  font-size: 12px;
  color: var(--text);
  text-align: center;
  word-break: break-all;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.close-button{
  display: flex;
  justify-content: center;
  align-items: center;
  width: 24px;
  height: 24px;
  background-color: var(--gray-dark);
  border-radius: 12px;
  position: absolute;
  top: 8px;
  right: 8px;
  color: var(--white);
  cursor: pointer;
}

.close-button:hover{
  opacity: 0.5;
}

.number-of-questions{
  width: 72px;
  font-weight: var(--weight-bold);
  font-size: var(--font-medium);
}


.number-of-questions-box{
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 24px;
  height: 40px;
  margin-top: -4px;
}

.number-of-questions-box-med{
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
}

.number-of-questions-box-mini{
  display: flex;
  justify-content: center;
  align-items: center;
}

.caution{
  font-size: 13px;
  color: var(--gray-dark);
  line-height: 1.6em;
  margin: 0px;
}


.n-of-q{
  width: 600px;
  flex: 1;
}

.sidebar-sp{
  display: none;
}

.modal-content h3{
  font-size: 14px;
  font-weight: var(--weight-bold);
  color: var(--text);
  margin: 0;
}

.modal-content p{
  font-size: 12px;
  color: var(--text);
  margin: 0;
  line-height: 1.6;
}

.modal-link{
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 0px;
  color: var(--primary);
  font-size: 12px;
  font-weight: var(--weight-bold);
  text-decoration: none;
  cursor: pointer;
}

@media (max-width: 1100px) {



.content-sub-wrapper{
  flex-direction: column;
}


}


@media (max-width: 864px) {


.number-of-questions-box{
  height: auto;
}

.column-mode{
  margin-top: 4px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.modal-container{
  bottom: calc(100% + 12px);
  left: -40px;
}

.modal-content{
  width: 200px;
}

}

@media (max-width: 540px) {

    
.sidebar{
      display: none;
    }

.sidebar-sp{
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.content{
  padding: 72px 16px 32px 16px;
}


.example img{
    width: 100%;
    box-shadow: var(--shadow-small);
    margin-top: 4px;
    transition: transform .2s ease;
    transform: scale(0.98);
}

.example img:hover{
    opacity: 70%;
    transform: scale(1.00);
}

.preview-item{
    width: 100%;
    height: fit-content;
  min-height: 64px;
}

.file-label{
  width: 100%;
  height: fit-content;
}

.monoicon{
    right: -40px;
    width: 60%;
}

}


</style>
