<template>
    <header>
        <router-link to="/" class="logo-link">
            <img src="https://image-for-printmaker.s3.ap-northeast-1.amazonaws.com/media/icons/icon.svg" height="38" class="top">
        </router-link>
            <ul>
                <router-link to="/similarquestions"  v-if="false">
                    <li>
                        <Icon icon="ix:image-filled" width="24" class="icon"/>
                        <p>画像で類題作成</p>
                    </li>
                </router-link>
                <router-link to="/about" target="_blank">
                <li>
                    <Icon icon="material-symbols:help-outline" width="24" class="icon"/>
                    <p>使い方</p>
                </li>
                </router-link>
                <li v-if="false">
                    <Icon icon="ion:school" width="20" class="icon"/>
                    <p>都立高入試対策</p>
                </li>
                <li v-if="false">
                    <Icon icon="streamline-ultimate:print-text" width="20" class="icon"/>
                    <p>問題リスト</p>
                </li>
            </ul>
    </header>
</template>
  
<script setup>
import { ref, onMounted } from 'vue'
import { Icon } from '@iconify/vue';
import axios from 'axios'
</script>

<style scoped>
header{
    position: fixed;
    top: 0px;
    left: 0px;
    width: 100vw;
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    padding: 12px 24px;
    box-shadow: var(--shadow-large);
    background-color: var(--white);
    z-index: 3;
}

ul{
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 48px;
}

li{
    display: flex;
    flex-direction: row;
    align-items: center;
    font-weight: var(--weight-bold);
    gap: 8px;
}

.top:hover{
    opacity: 70%;
}

li:hover{
    opacity: 70%;
}

.icon{
    color: var(--primary);
}

.logo-link{
    display: flex;
    align-items: center;
    height: 42px;
}

@media (max-width: 540px) {

header{
    padding: 12px 16px;
    }

.top{
    height: 32px;
}

.logo-link{
    display: flex;
    align-items: center;
    height: 32px;
}

li p{
    font-size: 14px !important;
}

.icon{
    width: 20px;
}
}
</style>
  