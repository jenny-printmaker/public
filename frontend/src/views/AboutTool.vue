<template>
    <Header></Header>
    <div class="main">
        <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/logo_monotone.svg" class="monoicon">
        <article>
        <h1>プリント自動作成ツール「ぷりんとメーカー」の使い方</h1>
        <h2>ぷりんとメーカーとは？</h2>
        <p>ぷりんとメーカーは、<strong>プリントを自動で生成できる無料サービス</strong>です。</p>
        <p>問題の画像やPDFをアップロードするか、文章で指示するだけで、AIが類題を生成し、A4サイズのプリントのフォーマットで出力します。
        <br>プリントはPDFファイルで出力されるため、すぐに印刷して使用いただけます。</p>
        <p>学校・塾の先生から保護者の方まで、<strong>どなたでもご利用いただけます</strong>。</p>
        <h2 id="image-pdf">使い方</h2>
        <p>作りたい問題のイメージ画像を用意し、<strong>アップロードするだけ</strong>です。
        <br>過去問のPDFファイル、問題を直接撮った写真やスクリーンショットなど、問題が写っている画像やPDFであれば何でもOKです。</p>
        <p>画像がない場合は、文章だけでも生成が可能です。</p>
        <div class="examples">
            <div class="example">
                <div class="ok-ng-title">
                    <Icon icon="mdi:circle-double" width="22" class="ok"/>
                    <h3 class="ok">式と文章だけの問題</h3>
                </div>
                <div class="line"></div>
                <p class="description">以下のような問題が生成可能です。</p>
                <ul class="ok-list">
                    <li>算数、数学の計算問題や文章題</li>
                    <li>英語の文法問題や英訳・和訳問題、単語テスト</li>
                    <li>理科や社会の一問一答</li>
                    <li>ルート、対数、連立方程式、化学式など、特殊記号が入った問題</li>
                </ul>
            </div>
            <div class="example">
                <div class="ok-ng-title">
                    <Icon icon="material-symbols:close" width="22" class="ng"/>
                    <h3 class="ng">図やグラフの問題、筆算の問題、長文問題</h3>
                </div>
                <div class="line red"></div>
                <p class="description">以下のような問題は生成できません。</p>
                <ul class="ng-list">
                    <li>角度や面積、高さなどを使う図形問題</li>
                    <li>グラフを使った関数の問題</li>
                    <li>筆算の問題</li>
                    <li>英語や国語の長文問題</li>
                </ul>
            </div>
        </div>
        <p class="caution">※生成されたプリントは自由にお使いいただけますが、元となる画像や文章のアップロードは著作権法で認められた範囲で行ってください。</p>
        <p class="caution">※AIによる自動生成のため、解答に誤りが含まれる可能性があります。ご利用・配布の際は、必ずご自身で内容をご確認ください。</p>
        <h2 id="secretword">ひみつのことば</h2>
        <p>ぷりんとメーカーでは、単調なプリントに遊び心を加えるため、<strong>ひみつのことば</strong>を設定できます。</p>
        <p>ひみつのことばを設定すると、<strong>問題の答えを並べ替えるとそのことばが完成する</strong>ように問題を生成し、
        <br>「次の答えになる問題の文字を並べてできる言葉は？」という問題がプリントの最後に出題されます。</p>
        <div class="example secretword">
            <div class="tag-contents">
                <div class="tag-problem-example"><div class="tag">問題例</div><p>ひみつのことばに「みかん」を設定</p></div>
                <div class="problem-example"><p><span class="character">か</span>3 + 2 =</p><p><span class="character">ん</span>a + 2a =</p></div>
                <div class="problem-example"><p><span class="character">と</span>100 + 10 =</p><p><span class="character">み</span>0.3 + 0.5 =</p></div>
            </div>
            <div class="tag-contents">
                <div class="tag">次の答えになる問題の文字を並べてできる言葉は？</div>
                <div class="answer-example"><p>0.8</p><p>5</p><p>3a</p></div>
                <div class="answer-example"><p>→ <span class="character">みかん</span></p></div>
            </div>
        </div>
        <h2 id="question-number">問題数</h2>
        <p>問題の種類が複数ある場合、各種類ごとの問題数か、全体の合計の問題数を指定できます。</p>
        <div class="example secretword">
            <div class="tag-contents">
                <div class="tag-problem-example"><div class="tag">使用画像例</div><p>足し算と引き算が写っている画像</p></div>
                <div class="problem-example"><p class="number"><span class="character">「各10問」</span></p><p class="description">→ 足し算が10問、引き算が10問の<span class="character">合計20問</span></p></div>
                <div class="problem-example"><p class="number"><span class="character number">「合計10問」</span></p><p class="description">→ 足し算が5問、引き算が5問の<span class="character">合計10問</span></p></div>
            </div>
        </div>
        <h2 id="example">生成例</h2>
        <div class="examples">
            <div class="example drill">
                <div class="upper-contents">
                    <div class="ok-ng-title">
                        <h3 class="ok">数学の計算問題</h3>
                    </div>
                    <div class="line"></div>
                    <div class="tag-contents">
                        <div class="tag"><p>使用画像</p></div>
                        <p>東京都立高校入試数学の大問1の写真</p>
                    </div>
                    <div class="tag-contents">
                        <div class="tag"><p>文章（プロンプト）</p></div>
                        <p>なし</p>
                    </div>
                    <div class="tag-contents">
                        <div class="tag"><p>ひみつのことば</p></div>
                        <p>「あいことば」</p>
                    </div>
                </div>
                <a href="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/pdf/example_math.pdf" target="__blank" class="example-file">
                    <div class="link-mark">プレビューを開く<Icon icon="pajamas:external-link" width="14"></Icon></div>
                    <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/math_thumbnail.png">
                </a>
            </div>
            <div class="example drill">
                <div class="upper-contents">
                    <div class="ok-ng-title">
                        <h3 class="ok">英語の文法問題</h3>
                    </div>
                    <div class="line"></div>
                    <div class="tag-contents">
                        <div class="tag"><p>使用画像</p></div>
                        <p>「To study every day is important.」という文章の画像</p>
                    </div>
                    <div class="tag-contents">
                        <div class="tag"><p>文章（プロンプト）</p></div>
                        <p>不定詞の和訳問題を作ってください。用法は混ぜてください。</p>
                    </div>
                </div>
                <a href="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/pdf/example_english.pdf" target="__blank" class="example-file">
                    <div class="link-mark">プレビューを開く<Icon icon="pajamas:external-link" width="14"></Icon></div>
                    <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/english_thumbnail.png">
                </a>
            </div>
            <div class="example drill">
                <div class="upper-contents">
                    <div class="ok-ng-title">
                        <h3 class="ok">理社の一問一答問題</h3>
                    </div>
                    <div class="line"></div>
                    <div class="tag-contents">
                        <div class="tag"><p>使用画像</p></div>
                        <p>なし</p>
                    </div>
                    <div class="tag-contents">
                        <div class="tag"><p>文章（プロンプト）</p></div>
                        <p>中2の歴史分野（中世）の一問一答の問題と、中2の理科（化学）の元素記号を答える一問一答の問題を作ってください。</p>
                    </div>
                </div>
                <a href="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/pdf/example_sci_soc.pdf" target="__blank" class="example-file">
                    <div class="link-mark">プレビューを開く<Icon icon="pajamas:external-link" width="14"></Icon></div>
                <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/sci_soc_thumbnail.png">
                </a>
            </div>
        </div>
        </article>
        <BottomButtonToTop></BottomButtonToTop>
    </div>
</template>

<script setup>
import { useHead } from '@unhead/vue'

// ページごとの設定値（動的に変えることも可能です）
const pageTitle = "使い方 - ぷりんとメーカー | 小中学生のための学習プリントをAIで無料自動作成！計算・文章題などの反復練習に"
const pageDescription = "学習プリントをAIで無料自動作成！計算・文章題・英単語・一問一答などのプリントが無料で楽に作れます。PDFで即ダウンロード・印刷可能。小学生・中学生の過去問対策や苦手克服など、反復練習に最適です。楽しい「ひみつのことば」でやる気UP。学校や家庭学習はもちろん、塾での商用利用も可能です。"
const pageUrl = "https://your-domain.com/tools/math" // 実際のURL
const imageUrl = "https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/ogp.png" // シェアされた時の画像URL

useHead({
  // 1. ブラウザのタブ名・検索結果のタイトル
  title: pageTitle,
  // タイトルテンプレート（例: ページ名 | サイト名）
  titleTemplate: (title) => title ? `${title} | PrintMaker` : 'PrintMaker',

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

import Header from '../components/Header.vue'
import BottomButtonToTop from '../components/BottomButtonToTop.vue'

import { Icon } from '@iconify/vue';

import { onMounted, nextTick } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

// データ読み込み関数（例）
const fetchData = async () => {
  // await axios.get(...)  <-- 何かデータを取る
  
  // データが取れた後、DOM更新を待ってからスクロール
  await nextTick() 
  
  if (route.hash) {
    const element = document.getElementById(route.hash.slice(1)) // #を取る
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' })
    }
  }
}

onMounted(() => {
  fetchData()
})

</script>

<style scoped>
h1{
    margin-bottom: 0em;
}

h2{
    margin-top: 1.4em;
    margin-bottom: 0.2em;
    border-left: 8px solid var(--primary);
    padding-left: 12px;
}

h3{
    font-size: 16px;
    line-height: 1em;
    margin: 0px;
}

p{
    margin-top: 0.5em;
    font-size: 16px;
    line-height: 1.8em;
    margin-bottom: 0.05em;
}

.description{
    font-size: 14px;
    line-height: 1.6em;
    margin-top: 4px;
}

.main{
    display: flex;
    flex-direction: column;
    height: 100lvh;
    width: 100vw;
}

.monoicon{
    position: fixed;
    z-index: -10;
    right: -80px;
    top: 0px;
    opacity: 20%;
    width: 40%;
}

article{
    display: flex;
    padding: 96px 32px 32px 32px;
    flex: 1;
    flex-direction: column;
    overflow-y: auto;
}

.caution{
    font-size: 13px;
    color: var(--gray-dark);
    line-height: 1.6em;
    margin: 0px;
}

.examples{
  display: flex;
  gap: 16px;
  margin-top: 16px;
  margin-bottom: 16px;
  width: 100%;
}

.example{
  display: flex;
  flex-direction: column;
  gap: 8px;
  background-color: var(--white);
  border: 1px solid var(--gray-light);
  border-radius: 8px;
  padding: 16px 20px;
  flex: 1;
}

.drill{
    padding: 20px;
    gap: 8px;
    justify-content: space-between;
}


.secretword{
    display: flex;
    flex-direction: row;
    margin-top: 8px;
}

.secretword .tag{
    margin-bottom: 4px;
}

.secretword .tag-contents{
    flex: 1;
    gap: 0px;
    margin-top: 0px;
}

.tag-problem-example{
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 8px;
}

.tag-problem-example p{
    font-size: 11px;
    line-height: 1em;
    margin-top: 0px;
    margin-bottom: 4px;
}

.secretword .tag{
    line-height: 1em;
    font-size: 13px;
    width: fit-content;
    font-weight: var(--weight-bold);
    background-color: var(--gray-light);
    padding: 6px 8px;
    border-radius: 4px;
}

.problem-example{
    display: flex;
    flex-direction: row;
    gap: 4px;
}

.problem-example p{
    width: 120px;
}

.problem-example p.description {
    width: fit-content;
    margin-top: 7px;
}

.problem-example p.number{
    width: 96px;
}

.character{
    font-weight: var(--weight-bold);
    color: var(--primary);
    margin-right: 4px; 
}

.answer-example{
    display: flex;
    flex-direction: row;
    gap: 16px;
}




.example img{
    width: 100%;
    box-shadow: var(--shadow-small);
    padding-top: 4px;
    transition: transform .2s ease;
    transform: scale(1.00);
}

.example a{
    overflow: hidden;
}


.example-file{
    position: relative;
}

.example-file:hover .link-mark{
    opacity: 100%;
}

.example-file:hover img{
    opacity: 70%;
    transform: scale(1.02);
}

.link-mark{
    transition: transform .5s ease;
    position: absolute;
    top: 20px;
    right: 16px;
    background-color: var(--white);
    color: var(--primary);
    padding: 4px 8px;
    border: 1px solid var(--primary);
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    font-size: 12px;
    font-weight: var(--weight-bold);
    z-index: 2;
    opacity: 0;
}

.upper-contents{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
}

.drill p{
    line-height: 1em;
    margin: 0px;
}

.ok-ng-title {
    display: flex;
    align-items: center;
    row-gap: 8px;
    column-gap: 8px;
}

.ok-ng-title p{
    line-height: 1em;
    margin: 0px;
}

.ok-ng-title h3{
    line-height: 1.6em;
    margin: 0px;
}

.title-icon{
    display: flex;
    gap: 4px;
    align-items: center;
    width: fit-content;
}

.title-icon p{
    width: fit-content;
}

.ok{
  color: var(--primary);
  width: fit-content;
}

.ng{
  color: var(--secondary);
  width: fit-content;
}



li{
    margin-left: 16px;
    line-height: 1.6em;
    font-weight: var(--weight-bold);
    margin-bottom: 4px;
}

.tag-contents{
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 4px;
}

.tag{
    background-color: var(--gray-light);
    padding: 6px 8px;
    width: fit-content;
    border-radius: 4px;
}

.tag-contents p{
    font-size: 14px;
    line-height: 1.6em;
}

.tag p{
    line-height: 1em;
    font-size: 13px;
    width: fit-content;
    font-weight: var(--weight-bold);
}

.line{
    height: 2px;
    background-color: var(--primary);
    width: 100%;
    flex-shrink: 0;
}

.red{
    background-color: var(--secondary);
}

h2{
    scroll-margin-top: 96px;
}





@media (max-width: 768px) {

.examples{
  flex-direction: column;
}

}

@media (max-width: 540px){


p{
  letter-spacing: 0.03em ;
  line-height: 1.8em ;
}
article{
  padding: 80px 16px 32px 16px;
}
.monoicon{
    right: -40px;
    width: 60%;
}
}


</style>
