<template>
    <div class="bottombutton">
        <button
          @click="createHandout"
          :disabled="isDisabled"
        >
            <Icon icon="streamline-ultimate:print-text" width="20" class="icon"/>
            <p>プリントを作成する</p>
        </button>
    </div>
</template>
  
<script setup>
import { ref, onMounted, watch, computed} from 'vue'
import { Icon } from '@iconify/vue';
import { useRouter } from 'vue-router'
const props = defineProps({
  dataFromTop: Object, // dataFromTopという名前のデータをObject型で受け取る
  extraPrompt: {
    type: String,
    default: ''
  },
  imageUrls: {
    type: Array,
    default: () => []
  }, // imageUrlsという名前のデータをArray型で受け取る（後方互換性のため）
  previewItems: {
    type: Array,
    default: () => []
  } // previewItems（画像とPDFの両方を含む）
});

const selectedQuestion = ref([])

const isDisabled = computed(() => {
    // 1. 画像またはPDFがあるかチェック
    // previewItemsが渡されている場合はそれを使用、そうでなければimageUrlsを使用（後方互換性）
    const hasFiles = props.previewItems && props.previewItems.length > 0 
      ? props.previewItems.length > 0
      : (props.imageUrls && props.imageUrls.length > 0);

    // 2. プロンプトがあるかチェック (null/undefined対策 + 空白のみ除去)
    // (props.extraPrompt || '') は、万が一 null が来ても空文字として扱うための保険です
    const hasText = (props.extraPrompt || '').trim().length > 0;

    // ファイルもテキストも「ない」場合に true (disabled) にする
    return !hasFiles && !hasText;
});

//この名前のイベントでemitします//
const emit = defineEmits(['create-handout']);

// ルーターをコンポーネントのトップレベルで初期化
const router = useRouter();

//問題リストページへのボタン遷移
function createHandout() {
    // iOS/LINEアプリ内ブラウザ対策:
    // window.open は「ユーザー操作の同期スタック」内で実行しないとブロックされやすい
    const routeData = router.resolve({ name: 'PdfViewer' })
    const newWindow = window.open(routeData.href, '_blank')
    emit('create-handout', newWindow);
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

button:hover:not(:disabled){
    background-color: var(--primary-button-hover);
}

button:disabled{
    background-color: var(--gray-dark);
    opacity: 0.4;
    cursor: not-allowed;
}

.icon{
    color: var(--white);
}
</style>
  