<template>
    <div class="question-list-box">
        <div v-if="loading" class="loading">
            読み込み中...
        </div>
        <div v-else-if="error" class="error">
            エラー: {{ error }}
        </div>
        <ul v-else class="question-list">  
            <li v-for="question in selectedQuestion" :key="question.id" class="question-item" @click="sendData()" >
                <div class="thumbnail-box">
                    <img 
                    :src="question.thumbnail" 
                    :alt="question.title" 
                    />
                </div>
                <div class="question-content">
                    <div class="question-header">
                        <div class="question-header-left">
                            <h3 class="question-title">{{ question.title }}</h3>
                        </div>
                        <ul class="unit-list">
                            <li class="unit-item small">{{ question.school }}学{{ question.grade }}年生</li>
                            <li v-for="unit in question.units" :key="unit" class="unit-item">{{ unit }}</li>
                        </ul>
                        <Icon class="delete" icon="fluent:delete-24-regular" width="24"/>
                    </div>
                    <p class="question-description">{{ question.description }}</p>
                    <div>
                        <input class="number-of-questions" type="number" value="5" v-model="question.number"></input>
                        問
                    </div>
                </div>
            </li>
        </ul>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Icon } from '@iconify/vue';
import axios from 'axios'

import QuestionSelectStatus from './QuestionSelectStatus.vue'

const numberOfQuestions = ref(10)

//親から受け取るデータはdefinePropsで指定
const props = defineProps({
  dataFromTop: Object,
  dataFromQuestionsList: Object,  // dataFromTopという名前のデータをObject型で受け取る
});

const questions = ref([])//問題のリスト
const selectedQuestion = ref([]); //選択した問題のリスト

//ローディング中かどうか（trueにしておいて、処理が終わったらfalseに）
const loading = ref(true)
//エラーかどうか（falseにしておいて、エラーが来たらtrueに）
const error = ref(null)

//send-dataという名前の関数でemitします//
const emit = defineEmits(['send-data-questions']);

// 親に送る関数
function sendData() {
    // 親に送るデータ（変更に気づかせるために毎回作り直す）
    const dataToSend = {}
    dataToSend.questions = selectedQuestion.value
    
    emit('send-data-questions', dataToSend);
}


//変化があったら

watch(() => props.dataFromQuestionsList, () => {
    if (props.dataFromQuestionsList){
        
    selectedQuestion.value = props.dataFromQuestionsList.questions.map(item => {
        return {
            ...item, 
            number: 5 
        };
    });
    loading.value = false
    }
    }, {
    immediate: true,
    deep: true
     }
)

</script>

<style scoped>
.question-list-box {
  display: flex;
  flex-direction: column;
  max-width: 1440px;
  flex: 1;
  overflow: scroll;
  margin: 0;
  padding: 96px 32px 32px 32px;
}

.question-list {
  display: flex;
  flex-direction: column;
  width: 100%;
  margin: 0;
  background-color: var(--white);
  padding: 0px 24px;
}

.question-item {
  display: flex;
  width: 100%;
  flex-direction: row;
  padding: 16px 0px;
  gap: 24px;
  background-color: var(--white);
}

.question-item:not(:last-child){
    border-bottom: 2px solid var(--gray-light);
}

.thumbnail-box{
    display: flex;
    width: 240px;
    height: 120px;
    overflow: hidden;
}

.question-content{
    display: flex;
    flex: 1;
    gap: 8px;
    flex-direction: column;
}

.question-header{
    display: flex;
    width: 100%;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
}

.question-header-left{
    display: flex;
    flex: 1;
    flex-direction: column;
    /*flex-direction: row*/
    justify-content: flex-start;
    align-items: flex-start;
    gap: 8px;
    /*gap: 16px;*/
}

.question-title{
    display: flex;
    align-items: center;
    width: auto;
    /*min-height: 32px;*/
}

.unit-list{
    display: flex;
    flex-direction: row;
    flex-wrap: wrap;
    gap: 8px;
}

.unit-item{
    display: flex;
    padding: 6px 12px;
    border: 1px solid var(--gray-light);
    border-radius: 16px;
    font-size: var(--font-small);
    background-color: var(--white);
}

.delete{
    color: var(--alert);
}

.number-of-questions{
    width: 96px;
    font-size: 16px;
}

.question-description{
    width: 100%;
}
</style>
