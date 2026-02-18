<template>
    <Header></Header>
    <div class="main">
        <div class="sidebar-questions">
                <QuestionListToPrint :dataFromQuestionsList="dataToQuestions"></QuestionListToPrint>
                <SidebarToPrint></SidebarToPrint>
        </div>
        <BottomButton :dataFromQuestionsList="dataToBottom"></BottomButton>
    </div>
</template>

<script setup>
import { ref, onMounted, computed, watch} from 'vue';
import { useRouter } from 'vue-router';
import { useDataStore } from '@/stores/dataStore'

import QuestionListToPrint from '../components/QuestionListToPrint.vue'
import Header from '../components/Header.vue'
import SidebarToPrint from '../components/SidebarToPrint.vue'
import BottomButton from '../components/BottomButton.vue'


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

//サイドバーから受け取ってQuestionListに流すデータの箱
const dataToQuestions = ref(null);
const dataToBottom = ref(null);

//pinia保管庫のインスタンスの呼び出し（常に共有）
const dataStore = useDataStore();
const receivedData = dataStore.temporaryData;


function forwardDataToQuestions() {
    dataToQuestions.value = receivedData.questions;
}

onMounted(() => {
    forwardDataToQuestions()}
)

</script>

<style scoped>
.main{
    display: flex;
    flex-direction: column;
    height: 100lvh;
    width: 100vw;
    overflow: hidden;
}

.sidebar-questions{
    display: flex;
    flex: 1;
    overflow: hidden;
}
</style>
