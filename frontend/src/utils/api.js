import axios from 'axios'

// バックエンドのベースURL
//
// - Render Static Site で /api を Redirect しない方針のため、フロントからバックエンドを直叩きします
// - 必ず /api まで含めたURLに正規化します（例: https://xxx.onrender.com/api）
const rawBase =
  import.meta.env.VITE_API_BASE_URL || 'https://basicdrillmaker-backend.onrender.com'

const API_BASE_URL = rawBase.replace(/\/+$/, '').endsWith('/api')
  ? rawBase.replace(/\/+$/, '')
  : `${rawBase.replace(/\/+$/, '')}/api`

// axiosインスタンスを作成
const api = axios.create({
  baseURL: API_BASE_URL,
})

// リクエストインターセプター（必要に応じて）
api.interceptors.request.use(
  (config) => {
    // リクエスト送信前の処理
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// レスポンスインターセプター（必要に応じて）
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    // エラーハンドリング
    return Promise.reject(error)
  }
)

export default api
