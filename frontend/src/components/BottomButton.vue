<template>
    <div class="bottombutton">
        <div v-if="selectedQuestion.length === 0" class="number-of-questions">
            問題を選択してください
        </div>
        <div v-else class="number-of-questions">
            <div class="number">{{selectedQuestion.length}}</div><div>問選択中</div>
        </div>
        <button @click="moveToQuestionsListPage">
            <Icon icon="streamline-ultimate:print-text" width="20" class="icon"/>
            <p>プリント作成画面へ</p>
        </button>
    </div>
</template>
  
<script setup>
import { ref, onMounted, watch } from 'vue'
import { Icon } from '@iconify/vue';
import axios from 'axios'
const props = defineProps({
  dataFromTop: Object // dataFromTopという名前のデータをObject型で受け取る
});

const selectedQuestion = ref([])

//send-dataという名前のイベントでemitします//
const emit = defineEmits(['move-to-questionslistpage']);
//問題リストページへのボタン遷移
function moveToQuestionsListPage() {
    emit('move-to-questionslistpage');
}

watch(() => props.dataFromTop, (newData) => {
  
  // 安全確認：newDataがnullでないことを確認してから、プロパティにアクセスする
  if (newData && newData.questions) {
    selectedQuestion.value = newData.questions
  }

}, { immediate: true });


</script>

<style scoped>

.number-of-questions{
    position: absolute;
    left: 40px;
    display: flex;
    align-items: center;
    gap: 2px;
}

.number{
    width: 24px;
    font-weight: var(--weight-bold);
    font-size: 20px;
}

.bottombutton{
    z-index: 1;
    width: 100%;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 12px 0;
    box-shadow: var(--shadow-large-bottom);
    background-color: var(--white);
    flex-shrink: 0;
}

button{
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    width: 320px;
    padding: 12px 0;
    background-color: var(--primary);
    color: var(--white);
    font-weight: var(--weight-bold);
    font-size: var(--font-medium);
    border-radius: 4px;
}

button:hover{
    background-color: var(--primary-button-hover);
}

.icon{
    color: var(--white);
}
</style>
  