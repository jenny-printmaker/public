<template>
    <Header></Header>
    <div class="main">
        <div class="sidebar-questions">
                <Sidebar @send-data-sidebar="forwardDataToQuestions"></Sidebar>
                <QuestionList :dataFromTop="dataToQuestions" @send-data-questions="forwardDataToBottom"></QuestionList>
        </div>
        <BottomButton @move-to-questionslistpage="moveToQuestionList" :dataFromTop="dataToBottom"></BottomButton>
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { useDataStore } from '@/stores/dataStore'

import QuestionList from '../components/QuestionList.vue'
import Header from '../components/Header.vue'
import Sidebar from '../components/Sidebar.vue'
import BottomButton from '../components/BottomButton.vue'

//サイドバーから受け取ってQuestionListに流すデータの箱
const dataToQuestions = ref(null); //school, grade, unit
const dataToBottom = ref(null); //selectedquestionsid

function forwardDataToQuestions(item) {
    dataToQuestions.value = item;
}

function forwardDataToBottom(item) {
    dataToBottom.value = item;
}

//ルーターインスタンスの呼び出し
const router = useRouter();
//pinia保管庫のインスタンスの呼び出し(常に共有)
const dataStore = useDataStore();

function moveToQuestionList() {
  const dataBeyondPage = {
    questions: dataToBottom.value,
    conditions: dataToQuestions.value,
    isUrgent: true
  };

  dataStore.setData(dataBeyondPage);

  router.push({ name: 'QuestionsList' });
}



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
