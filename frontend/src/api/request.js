import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

// Create axios instance
const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor
api.interceptors.request.use(
  config => {
    // Add auth token if exists
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    console.error('Request error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('Response error:', error)
    
    if (error.response) {
      const { status, data } = error.response
      
      // Handle 401 Unauthorized
      if (status === 401) {
        ElMessage.error('登录已过期，请重新登录')
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        router.push('/login')
        return Promise.reject(error)
      }
      
      // Handle 403 Forbidden
      if (status === 403) {
        ElMessage.error('权限不足')
        return Promise.reject(error)
      }
      
      // Handle 404 Not Found
      if (status === 404) {
        ElMessage.error(data.detail || '资源不存在')
        return Promise.reject(error)
      }
      
      // Handle 500 Internal Server Error
      if (status >= 500) {
        ElMessage.error('服务器错误，请稍后重试')
        return Promise.reject(error)
      }
      
      // Handle other errors
      if (data && data.detail) {
        ElMessage.error(data.detail)
      } else {
        ElMessage.error('请求失败')
      }
    } else if (error.request) {
      // Network error
      ElMessage.error('网络错误，请检查网络连接')
    } else {
      ElMessage.error('请求错误')
    }
    
    return Promise.reject(error)
  }
)

export default api
