import axios from 'axios'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '',
  timeout: 60000
})

service.interceptors.response.use(
  (response) => {
    if (response.config.responseType === 'blob') {
      return response.data
    }
    return response.data
  },
  (error) => Promise.reject(error)
)

export const getInspectFactories = () => {
  return service({ url: '/api/inspect/factory/list', method: 'get' })
}

export const getInspectTaskPage = (params) => {
  return service({ url: '/api/inspect/task/page', method: 'get', params })
}

export const getInspectTaskSummary = (params) => {
  return service({ url: '/api/inspect/task/summary', method: 'get', params })
}

export const getInspectTaskDetail = (taskNo) => {
  return service({ url: '/api/inspect/task/detail', method: 'get', params: { taskNo } })
}

export const exportInspectTasks = (taskNos) => {
  return service({
    url: '/api/inspect/task/export',
    method: 'post',
    data: { taskNos },
    responseType: 'blob'
  })
}
