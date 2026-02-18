import { defineStore } from 'pinia';
import { ref } from 'vue';

//第一引数はpiniaが使う用
export const useDataStore = defineStore('data', () => {
    // 渡したいデータを保管する場所
    const temporaryData = ref(null);
  
    // データを保管庫に入れるための関数(メソッド)を作成
    function setData(data) {
      temporaryData.value = data;
    }
  
    return { temporaryData, setData };
  },
  {
    persist: true 
  });

  // const DataStore = useDataStore();でインスタンスを作成（常に共有される）
  // DataStore.setData(data)で、データがセットできる