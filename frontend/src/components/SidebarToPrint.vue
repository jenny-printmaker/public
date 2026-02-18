<template>
    <div class="sidebar">
        <div class="secretword">
            <h2>プリントのタイトル</h2>
            <textarea v-model="title" class="title-text" maxlength="20" @keydown.enter.prevent></textarea> 
        </div>
        <div class="line"></div>
        <div class="secretword">
            <div class="h2-box">
                <h2>ひみつのことば</h2>
                <div 
                  class="icon-help-wrapper"
                  @mouseenter="showModal('secretWord')"
                  @mouseleave="hideModal('secretWord')"
                >
                  <Icon icon="material-symbols:help-outline" width="20" class="icon-help"/>
                  <div 
                    class="modal-container"
                    :class="{ 'modal-visible': visibleModals.secretWord }"
                    @mouseenter="showModal('secretWord')"
                    @mouseleave="visibleModals.secretWord = false"
                  >
                    <div class="modal-content">
                      <h3>ひみつのことば</h3>
                      <p>問題の答えを並べ替えるとそのことばが完成するように問題を生成します。</p>
                      <a href="/about#secretword" target="_blank" class="modal-link">使い方を見る<Icon icon="formkit:arrowright" width="16"/></a>
                    </div>
                  </div>
                </div>
            </div>
            <input type="radio" id="no" value="false" v-model="modeSecretword">
            <label for="no">設定しない</label>
            <input type="radio" id="yes" value="true" v-model="modeSecretword">
            <label for="yes">設定する</label>
            <textarea v-model="secretWord" class="title-text" maxlength="20" @keydown.enter.prevent value="あいことば" :disabled="modeSecretword === 'false' || modeSecretword === false"></textarea>
        </div>
        <div class="line" v-if="false"></div>
        <div class="secretword" v-if="false">
            <h3>プリントの解答</h3>
            <input type="radio" id="unite" value="unite" v-model="modeAnswer">
            <label for="unite">同じファイルにする</label>
            <input type="radio" id="separate" value="separate" v-model="modeAnswer">
            <label for="separate">別のファイルにする</label>
        </div>
        <div class="line"></div>
        <div class="secretword">
            <h2>プリントの見本</h2>
            <router-link to="/about#example" target="_blank" class="example">
                <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/math_thumbnail.png">
            </router-link>
        </div>
    </div>
</template>
  
<script setup>
import { ref, onMounted, onUnmounted, watch} from 'vue'
import { Icon } from '@iconify/vue';
import axios from 'axios'
import { useRouter } from 'vue-router';

const router = useRouter();

const modeSecretword = ref(false);
const modeAnswer = ref("unite");
const title = ref("練習プリント");
const secretWord = ref("あいことば");

// fetchSidebar内で参照しているため定義しておく（UI表示には現在未使用）
const loading = ref(false)
const error = ref(null)

// モーダルの表示状態管理
const visibleModals = ref({
  secretWord: false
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
  }, 500);
}

// タイマーをクリア
function clearModalTimer(modalId) {
  if (modalTimers[modalId]) {
    clearTimeout(modalTimers[modalId]);
    modalTimers[modalId] = null;
  }
}


//send-dataという名前のイベントでemitします//
const emit = defineEmits(['send-data-sidebar']);
// 親に送る関数
function sendData() {
    // 親に送るデータ（変更に気づかせるために毎回作り直す）
    const dataToSend = {}
    dataToSend.modeSecretword = modeSecretword.value
    dataToSend.modeAnswer = modeAnswer.value
    dataToSend.secretWord = secretWord.value
    dataToSend.title = title.value

    emit('send-data-sidebar', dataToSend);
}


const fetchSidebar = async () => {
  try {
    loading.value = true
    error.value = null

    sendData()
    
} catch (err) {
    // axiosは404や500エラーも自動でcatchしてくれる
    error.value = `接続エラー: ${err.message}`
    console.error('Error fetching questions:', err)

  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchSidebar()
})

watch([title, modeSecretword, modeAnswer, secretWord], () => {
    sendData();
});

// コンポーネントがアンマウントされたときにタイマーをクリーンアップ
onUnmounted(() => {
  Object.keys(modalTimers).forEach(modalId => {
    clearModalTimer(modalId);
  });
})

</script>

<style scoped>




h2{
    font-size: 16px;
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
  left: -128px;
  opacity: 0;
  visibility: hidden;
  transition: opacity 0.2s ease, visibility 0.2s ease;
  z-index: 4;
  width: 208px;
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
  width: 100%;
  white-space: normal;
  word-wrap: break-word;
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
  gap:0px;
  color: var(--primary);
  font-size: 12px;
  font-weight: var(--weight-bold);
  text-decoration: none;
  cursor: pointer;
}

.sidebar{
    display: flex;
    flex-direction: column;
    overflow-x: visible;
    overflow-y: auto;
    width: 240px;
    min-width: 240px;
    flex-shrink: 0;
    height: 100%;
    border-left: 2px solid var(--gray-light);
    background-color: var(--white);
    padding: 96px 16px 0px 16px;
    font-size: var(--font-medium);
    font-weight: var(--weight-superbold);
    gap: 16px;
    position: relative;
    z-index: 2;
}

.secretword{
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.title-text{
    height: 64px;
}

.radio{
    display: flex;
    gap: 6px;
}

.line{
    height: 2px;
    background-color: var(--gray-light);
    width: 100%;
    flex-shrink: 0;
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

.example{
    overflow: hidden;
    margin-top: -8px;
}



</style>
  