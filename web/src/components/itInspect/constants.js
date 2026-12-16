/**
 * 巡检页面常量与展示转换
 */

export const CATEGORY_COLORS = {
  server: '#338BFF',
  vm: '#67C23A',
  service: '#E6A23C',
  device: '#F56C6C',
  system: '#909399'
}

export const categoryColor = (key) => CATEGORY_COLORS[key] || '#909399'

export const isInspectOk = (res) => res && (res.code === 0 || res.code === 10200)

export const statusTagType = (status) => {
  if (status === 'err') return 'danger'
  if (status === 'warn') return 'warning'
  return 'success'
}

export const statusText = (status) => {
  if (status === 'err') return '异常'
  if (status === 'warn') return '预警'
  return '达标'
}

export const taskResultClass = (task) => {
  if (task.errCount > 0) return 'tag-err'
  if (task.warnCount > 0) return 'tag-warn'
  return 'tag-ok'
}

export const taskResultText = (task) => {
  if (task.errCount > 0) return '异常 ' + task.errCount + ' · 预警 ' + task.warnCount
  if (task.warnCount > 0) return '预警 ' + task.warnCount
  return '正常'
}
