<template>
    <div class="question-list-box">
        <div v-if="loading" class="loading">
            読み込み中...
        </div>
        <div v-else-if="error" class="error">
            エラー: {{ error }}
        </div>
        <ul v-else class="question-list">  
            <li v-for="question in questions" :key="question.id" class="question-item" :class="{ 'is-selected': selectedQuestion.includes(question) }" @click="adddeleteItem(question); sendData()" >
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
                            <p class="question-description">{{ question.description }}</p>
                        </div>
                        <QuestionSelectStatus>
                            <div v-if="selectedQuestion.includes(question)" class="status">
                                <p v-if="selectedQuestion.includes(question)">選択中</p>
                            </div>
                            <div v-else class="status">
                                <Icon icon="octicon:plus-16" width="16"/>
                                <p>この問題を使用</p>
                            </div>
                        </QuestionSelectStatus>
                    </div>
                    <ul class="unit-list">
                        <li class="unit-item small">{{ question.school }}学{{ question.grade }}年生</li>
                        <li v-for="unit in question.units" :key="unit" class="unit-item">{{ unit }}</li>
                    </ul>
                </div>
            </li>
        </ul>
    </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { Icon } from '@iconify/vue';
import api from '@/utils/api'

import QuestionSelectStatus from './QuestionSelectStatus.vue'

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


//問題を取得
const fetchQuestions = async () => {
  try {
    loading.value = true
    error.value = null

    const response = await api.get('/questions/', {
        params: {
            school: props.dataFromTop.schoolId,
            grade: props.dataFromTop.gradeId,
            units: props.dataFromTop.unitId,
      }
    })
    // axiosは自動でJSONを変換してくれるので、.dataで直接アクセスできる
    questions.value = response.data
    
} catch (err) {
    // axiosは404や500エラーも自動でcatchしてくれる
    error.value = `接続エラー: ${err.message}`
    console.error('Error fetching questions:', err)

  } finally {
    loading.value = false
  }
}

//選択状態を管理
function adddeleteItem(item) {
const index = selectedQuestion.value.indexOf(item);
  // .includes() を使って、IDが含まれているかを直接チェック
  if (selectedQuestion.value.includes(item)) {
    // 含まれていれば削除する(index番目の場所から、1つだけ削除)
    selectedQuestion.value.splice(index, 1);
  } else {
    // 含まれていなければ追加する
    selectedQuestion.value.push(item);
  }
}

//マウントされたら
/*onMounted(() => {
    //props.dataFromTopを監視し、変化があってから実行
    watch(() => props.dataFromTop, () => {
        console.log(props.dataFromTop)
        fetchQuestions()}
    )
})*/

watch(() => props.dataFromTop, () => {
        if (props.dataFromTop){
        fetchQuestions()
        }
    }, {
    immediate: true,
    deep: true
     }
)

watch(() => props.dataFromQuestionsList, () => {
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
}

.question-list {
  display: flex;
  flex-direction: column;
  width: 100%;
  margin: 0;
  gap: 8px;
  padding: 88px 32px 32px 32px;
}

.question-item {
  display: flex;
  width: 100%;
  flex-direction: row;
  border: 2px solid var(--gray-light);
  border-radius: 8px;
  padding: 16px 24px;
  gap: 24px;
  background-color: var(--white);
}

.question-item:hover{
    background-color: var(--primary-hover);
}

.is-selected.question-item{
    border: 2px solid var(--secondary);
}

.is-selected.question-item:hover{
    background-color: var(--secondary-hover);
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
    flex-direction: column;
    justify-content: space-between;
}

.question-header{
    display: flex;
    width: 100%;
    flex-direction: row;
    justify-content: space-between;
    align-items: flex-start;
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
    max-width: 50%;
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

.status{
    font-weight: var(--weight-bold);
    color: var(--primary);
    width: 160px;
    display: flex;
    flex-direction: row;
    justify-content: center;
    align-items: center;
    gap: 8px;
    padding: 8px 0px;
    border: 1px solid var(--primary);
    border-radius: 8px;
    background-color: var(--white);
}

.is-selected .status{
    color: var(--secondary);
    border: 1px solid var(--secondary);
}

.question-description{
    width: 100%;
}
</style>
