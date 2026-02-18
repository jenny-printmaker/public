<template>
    <div class="sidebar">
        <div class="tag-school">
            <button v-for="school in schools" @click="selectSchool(school.id)" :class="{'elementary': school.id === 2, 'juniorhigh': school.id === 1, 'is-selected': selectedSchoolId === school.id}" class="school">{{ school.title }}学校</button>
        </div>
        <div v-if="loading" class="loading">
            読み込み中...
        </div>
        <div v-else-if="error" class="error">
            エラー: {{ error }}
        </div>
        <div v-else class="tag-grade-and-unit">
            <div class="list-scroll">
                <h3>学年</h3>
                <div class="tag-grade tag-list">
                    <button :class="{'is-selected': !selectedGradeId}" class="grade tag" @click="resetGrade()" >全て</button>
                    <button v-for="grade in grades" @click="selectGrade(grade.id)" :class="{'is-selected': selectedGradeId === grade.id}" class="grade tag">{{ grade.title }}年生</button>
                </div>
                <div class="line"></div>
                <h3>単元</h3>
                <div class="tag-unit tag-list">
                    <button :class="{'is-selected': !selectedUnitId}" class="unit tag" @click="resetUnit()">全て</button>
                    <button v-for="unit in units" @click="selectUnit(unit.id)" :class="{'is-selected': selectedUnitId === unit.id}" class="unit tag">{{ unit.title }}</button>
                </div>
            </div>
        </div>
    </div>
</template>
  
<script setup>
import { ref, onMounted } from 'vue'
import { Icon } from '@iconify/vue';
import api from '@/utils/api'

const schools = ref([])
const selectedSchoolId = ref(1)

const grades = ref([])
const allGrades = ref([]) // 先に全ての学年データを取得
const filteredGrades = ref([]) 
const selectedGradeId = ref(null)

const units = ref([])
const allUnits = ref([]) // 先に全ての単元データを取得
const filteredUnits = ref([]) 
const selectedUnitId = ref(null)


//send-dataという名前のイベントでemitします//
const emit = defineEmits(['send-data-sidebar']);
// 親に送る関数
function sendData() {
    // 親に送るデータ（変更に気づかせるために毎回作り直す）
    const dataToSend = {}
    dataToSend.schoolId = selectedSchoolId.value
    //空でなければフィルターに追加
    if (selectedGradeId.value){
        dataToSend.gradeId = selectedGradeId.value
    }
    if (selectedUnitId.value){
        dataToSend.unitId = selectedUnitId.value
    }
    // emit(発生させるイベント、親に送るデータ）
    emit('send-data-sidebar', dataToSend);
}

//ローディング中かどうか（trueにしておいて、処理が終わったらfalseに）
const loading = ref(true)
//エラーかどうか（falseにしておいて、エラーが来たらtrueに）
const error = ref(null)


//学校、単元、学年を取得
const fetchSidebar = async () => {
  try {
    loading.value = true
    error.value = null

    const responseSchool = await api.get('/schools/')
    const responseGrade = await api.get('/grades/')
    const responseUnit = await api.get('/units/')

    //いったん全部入れて、後からフロントでフィルター//
    schools.value = responseSchool.data
    allGrades.value = responseGrade.data

    if (selectedSchoolId.value == 1) {
        filteredGrades.value = allGrades.value.filter(item => item.title < 4)
    } else {
        filteredGrades.value = allGrades.value.filter(item => item.title >= 4)
    }
    allUnits.value = responseUnit.data
    if (selectedSchoolId.value == 1) {
        filteredUnits.value = allUnits.value.filter(item => item.school == "中")
    } else {
        filteredUnits.value = allUnits.value.filter(item => item.school == "小")
    }
    grades.value = filteredGrades.value
    units.value = filteredUnits.value

    sendData()
    
} catch (err) {
    // axiosは404や500エラーも自動でcatchしてくれる
    error.value = `接続エラー: ${err.message}`
    console.error('Error fetching questions:', err)

  } finally {
    loading.value = false
  }
}

//学校を変更
async function selectSchool(itemId) {
    //idを送って問題を変えてもらう
    selectedSchoolId.value = itemId;
    selectedGradeId.value = null;
    selectedUnitId.value = null;
    sendData()

    //表示するタグを変える
    if (selectedSchoolId.value == 1) {
        filteredGrades.value = allGrades.value.filter(item => item.title < 4)
    } else {
        filteredGrades.value = allGrades.value.filter(item => item.title >= 4)
    }
    if (selectedSchoolId.value == 1) {
        filteredUnits.value = allUnits.value.filter(item => item.school == "中")
    } else {
        filteredUnits.value = allUnits.value.filter(item => item.school == "小")
    }

    grades.value = filteredGrades.value
    units.value = filteredUnits.value
}

function selectGrade(itemId) {
    selectedGradeId.value = itemId;
    sendData()
}

function selectUnit(itemId) {
    selectedUnitId.value = itemId;
    sendData()
}

function resetGrade() {
    selectedGradeId.value = null;
    sendData()
}

function resetUnit() {
    selectedUnitId.value = null;
    sendData()
}

//マウントされたら
onMounted(() => {
  fetchSidebar()
})
</script>

<style scoped>
.sidebar{
    display: flex;
    flex-direction: column;
    overflow: hidden;
    width: 240px;
    height: 100%;
    top: 0px;
    left: 0px;
    border-right: 2px solid var(--gray-light);
    background-color: var(--gray-light);
    padding-top: 72px;
    font-size: var(--font-medium);
    font-weight: var(--weight-superbold);
}

.tag-school{
    display: flex;
    width: 100%;
    height: auto;
    font-weight: inherit;
}

.school{
    flex: 1;
    padding: 8px 0px;
    height: auto;
    font-weight: inherit;
}

.school.is-selected{
    background-color: var(--white);
    color: var(--primary);
}

.elementary{
    border-radius: 0 8px 0 0;
}

.juniorhigh{
    border-radius: 8px 0 0 0;
}

.tag-grade-and-unit{
    display: flex;
    flex-direction: column;
    background-color: var(--white);
    flex: 1;
    font-weight: inherit;
    overflow: hidden;
}

.list-scroll{
    display: flex;
    flex-direction: column;
    padding: 16px;
    gap: 8px;
    font-weight: inherit;
    flex: 1;
    overflow: scroll;
}

.tag-list{
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    font-weight: inherit;
}

.tag{
    display: flex;
    align-items: center;
    padding: 4px 16px;
    border-radius: 4px;
    width: 100%;
}

.tag:hover{
    background-color: var(--primary-hover);
}

.line{
    height: 2px;
    background-color: var(--gray-light);
    width: 100%;
    flex-shrink: 0;
    margin-bottom: 4px;
}

.is-selected{
    background-color: var(--primary-selected);
    color: var(--primary);
}

.is-selected:hover{
    background-color: var(--primary-selected);
}

</style>
  