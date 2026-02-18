import { createRouter, createWebHistory } from 'vue-router'
import TopPage from '../views/TopPage.vue'
import QuestionsListPage from '../views/QuestionsListPage.vue'
import SimilarQuestionsPage from '../views/SimilarQuestionsPage.vue'
import PdfViewer from '@/views/PdfViewer.vue';
import AboutTool from '@/views/AboutTool.vue';

const routes = [
  {
    path: '/',
    name: 'Top',
    component: SimilarQuestionsPage
  },
  {
    path: '/questionslist',
    name: 'QuestionsList',
    component: QuestionsListPage
  },
  {
    path: '/similarquestions',
    name: 'SimilarQuestions',
    component: SimilarQuestionsPage
  },
  {
    path: '/pdf',
    name: 'PdfViewer',
    component: PdfViewer
  },
  {
    path: '/about',
    name: 'AboutTool',
    component: AboutTool
  },
]

const router = createRouter({
  history: createWebHistory(),
  
  routes,

  scrollBehavior(to, from, savedPosition) {
    // 1. ブラウザの「戻る」ボタンなどを押したときは、元の位置に戻る
    if (savedPosition) {
      return savedPosition
    }
    // 2. URLに #id (ハッシュ) がある場合は、そこへスクロールする
    if (to.hash) {
      return {
        el: to.hash,
        behavior: 'smooth', // 'smooth'でなめらかに、'auto'でパッと移動
      }
    }
    // 3. それ以外（通常のページ遷移）は一番上へ
    return { top: 0 }
  }
})

export default router