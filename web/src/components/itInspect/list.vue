<template>
  <div>
    <el-card shadow="never" class="inspect-card">
      <div class="page-head">
        <div>
          <div class="page-title">数据采集平台系统自动巡检报告</div>
          <div class="page-desc">自动巡检服务器、虚拟机、服务与单机设备采集状态，异常结果同步推送钉钉群</div>
        </div>
      </div>

      <el-form :inline="true" size="small" class="filter-form">
        <el-form-item label="巡检日期">
          <el-date-picker v-model="filters.dateRange" type="daterange" unlink-panels
                          range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期"
                          value-format="YYYY-MM-DD" style="width: 240px"></el-date-picker>
        </el-form-item>
        <el-form-item label="子工厂" v-if="factories.length > 1">
          <template v-if="factories.length <= 4">
            <el-button size="small" :type="filters.factoryCode === '' ? 'primary' : 'default'"
                       @click="switchFactory('')">全部</el-button>
            <el-button v-for="f in factories" :key="f.code" size="small"
                       :type="filters.factoryCode === f.code ? 'primary' : 'default'"
                       @click="switchFactory(f.code)">{{ f.name }}</el-button>
          </template>
          <el-select v-else v-model="filters.factoryCode" clearable placeholder="全部" style="width: 140px">
            <el-option label="全部" value=""></el-option>
            <el-option v-for="f in factories" :key="f.code" :label="f.name" :value="f.code"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="巡检结果">
          <el-select v-model="filters.result" clearable placeholder="全部" style="width: 120px">
            <el-option label="全部" value=""></el-option>
            <el-option label="异常" value="err"></el-option>
            <el-option label="预警" value="warn"></el-option>
            <el-option label="正常" value="ok"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="small" @click="search">查询</el-button>
          <el-button size="small" @click="reset">重置</el-button>
        </el-form-item>
        <span class="filter-hint">筛选条件同时作用于指标汇总与任务列表</span>
      </el-form>

      <div class="sec-title">
        <span>指标汇总</span>
        <span class="sec-sub" v-if="summary">
          筛选共 {{ summary.taskCount }} 次巡检
          <template v-if="summary.latest">，最近 {{ summary.latest.factoryName }} {{ summary.latest.inspectTime }}</template>
        </span>
        <el-button v-if="summary && summary.latest" type="text" size="small"
                   @click="openDetail(summary.latest.taskNo)">查看该次报告 ›</el-button>
      </div>

      <div class="kpis">
        <div class="kpi total"><div class="k">巡检任务数（筛选内）</div><div class="v">{{ summary ? summary.taskCount : 0 }}<span class="u">次</span></div></div>
        <div class="kpi ok"><div class="k">最近一次巡检对象</div><div class="v">{{ summary && summary.latest ? summary.latest.totalCount : 0 }}<span class="u">项</span></div></div>
        <div class="kpi warn"><div class="k">预警累计</div><div class="v">{{ summary ? summary.warnTotal : 0 }}<span class="u">项</span></div></div>
        <div class="kpi err"><div class="k">异常累计</div><div class="v">{{ summary ? summary.errTotal : 0 }}<span class="u">项</span></div></div>
      </div>

      <div class="sumgrid" v-if="displayCategories.length">
        <div class="sumcard" v-for="c in displayCategories" :key="c.category">
          <div class="sumcard-t"><i class="bar" :style="{background: catColor(c.category)}"></i>{{ c.name }}</div>
          <div class="sumcard-n">
            最近一次 {{ latestCategory(c.category).total || 0 }} 项 ·
            累计 <span class="ok">正常 {{ c.ok }}</span> ·
            <span class="warn">预警 {{ c.warn }}</span> ·
            <span class="err">异常 {{ c.err }}</span>
          </div>
          <div class="sumcard-hl">{{ latestText(c.category) }}</div>
        </div>
      </div>
      <div v-else class="empty-tip">
        {{ summary && summary.taskCount ? '本次巡检无分类明细，详见异常提示。' : '当前筛选条件下无巡检记录，指标为空。' }}
      </div>
    </el-card>

    <el-card shadow="never" class="inspect-card">
      <div class="sec-title">
        <span>巡检任务列表</span>
        <span class="sec-sub">共 {{ total }} 条</span>
        <div class="sec-actions">
          <el-button size="small" @click="toggleAll">{{ allSelected ? '取消全选' : '全选' }}</el-button>
          <el-button size="small" type="primary" @click="batchExport">⬇ 批量导出 ZIP</el-button>
        </div>
      </div>
      <el-table ref="taskTable" :data="tasks" row-key="taskNo" border size="small" v-loading="loading"
                @selection-change="onSelectionChange" style="width: 100%">
        <el-table-column type="selection" :reserve-selection="true" width="45" align="center"></el-table-column>
        <el-table-column prop="taskNo" label="巡检任务号" min-width="210"></el-table-column>
        <el-table-column prop="inspectTime" label="巡检时间" min-width="160"></el-table-column>
        <el-table-column prop="factoryName" label="子工厂" min-width="90" align="center"></el-table-column>
        <el-table-column label="服务器" min-width="90" align="center">
          <template #default="s">{{ catCount(s.row, 'server') }}</template>
        </el-table-column>
        <el-table-column label="虚拟机" min-width="80" align="center">
          <template #default="s">{{ catCount(s.row, 'vm') }}</template>
        </el-table-column>
        <el-table-column label="服务" min-width="80" align="center">
          <template #default="s">{{ catCount(s.row, 'service') }}</template>
        </el-table-column>
        <el-table-column label="单机设备" min-width="100" align="center">
          <template #default="s">{{ catCount(s.row, 'device') }}</template>
        </el-table-column>
        <el-table-column label="巡检结果" min-width="140" align="center">
          <template #default="s"><span :class="resultClass(s.row)">{{ resultText(s.row) }}</span></template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center">
          <template #default="s">
            <el-button type="text" size="small" @click="openDetail(s.row.taskNo)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination background layout="total, prev, pager, next, sizes" :total="total"
                     :page-size="limit" :current-page="page" :page-sizes="[10, 20, 50]"
                     @current-change="onPageChange" @size-change="onSizeChange"
                     style="margin-top: 12px; text-align: right"></el-pagination>
    </el-card>
  </div>
</template>

<script>
import { ElMessage } from 'element-plus'
import {
  getInspectTaskPage,
  getInspectTaskSummary,
  getInspectTaskDetail,
  exportInspectTasks
} from '../../api/itInspect'
import {
  categoryColor,
  isInspectOk,
  taskResultClass,
  taskResultText
} from './constants'

export default {
  name: 'InspectList',
  props: {
    factories: { type: Array, default: function () { return [] } }
  },
  data() {
    return {
      filters: {
        dateRange: [],
        factoryCode: '',
        result: ''
      },
      tasks: [],
      total: 0,
      page: 1,
      limit: 10,
      loading: false,
      selections: [],
      allSelected: false,
      summary: null,
      latestStats: {}
    }
  },
  computed: {
    displayCategories() {
      var cats = (this.summary && this.summary.categories) ? this.summary.categories : []
      return cats.filter(function (c) { return c.category !== 'system' })
    }
  },
  created() {
    this.initDateRange()
    if (this.factories.length === 1) {
      this.filters.factoryCode = this.factories[0].code
    }
    this.loadList()
  },
  methods: {
    initDateRange() {
      var end = new Date()
      var start = new Date()
      start.setDate(start.getDate() - 6)
      this.filters.dateRange = [this.fmt(start), this.fmt(end)]
    },
    fmt(d) {
      var y = d.getFullYear()
      var m = ('0' + (d.getMonth() + 1)).slice(-2)
      var day = ('0' + d.getDate()).slice(-2)
      return y + '-' + m + '-' + day
    },
    params() {
      return {
        startDate: this.filters.dateRange && this.filters.dateRange[0] ? this.filters.dateRange[0] : '',
        endDate: this.filters.dateRange && this.filters.dateRange[1] ? this.filters.dateRange[1] : '',
        factoryCode: this.filters.factoryCode,
        result: this.filters.result
      }
    },
    ok(res) {
      return isInspectOk(res)
    },
    loadList() {
      var that = this
      this.loading = true
      var p = this.params()
      p.page = this.page
      p.limit = this.limit
      getInspectTaskPage(p).then(function (res) {
        that.loading = false
        if (that.ok(res)) {
          that.tasks = (res.data && res.data.list) || []
          that.total = (res.data && res.data.total) || 0
        } else {
          that.tasks = []
          that.total = 0
        }
      }).catch(function () {
        that.loading = false
      })
      this.loadSummary()
    },
    loadSummary() {
      var that = this
      getInspectTaskSummary(this.params()).then(function (res) {
        if (!that.ok(res)) {
          that.summary = null
          that.latestStats = {}
          return
        }
        that.summary = res.data
        that.latestStats = {}
        if (that.summary && that.summary.latest) {
          that.loadLatestStats(that.summary.latest.taskNo)
        }
      }).catch(function () {
        that.summary = null
        that.latestStats = {}
      })
    },
    loadLatestStats(taskNo) {
      var that = this
      getInspectTaskDetail(taskNo).then(function (res) {
        if (!that.ok(res) || !res.data) return
        var stats = {}
        ;(res.data.sections || []).forEach(function (sec) {
          var bad = []
          sec.items.forEach(function (x) {
            if (x.status !== 'ok') bad.push(x.objectName + ' ' + x.actualValue)
          })
          stats[sec.key] = { total: sec.items.length, text: bad.length ? bad.join('、') : '全部正常' }
        })
        that.latestStats = stats
      }).catch(function () {
        that.latestStats = {}
      })
    },
    latestCategory(key) {
      return this.latestStats[key] || { total: 0, text: '' }
    },
    latestText(key) {
      var item = this.latestCategory(key)
      return item.text || (item.total ? '全部正常' : '本次无数据')
    },
    clearSelection() {
      this.selections = []
      this.allSelected = false
      if (this.$refs.taskTable) {
        this.$refs.taskTable.clearSelection()
      }
    },
    search() {
      this.page = 1
      this.clearSelection()
      this.loadList()
    },
    reset() {
      this.initDateRange()
      this.filters.factoryCode = this.factories.length === 1 ? this.factories[0].code : ''
      this.filters.result = ''
      this.page = 1
      this.clearSelection()
      this.loadList()
    },
    switchFactory(code) {
      this.filters.factoryCode = code
      this.page = 1
      this.clearSelection()
      this.loadList()
    },
    onPageChange(p) {
      this.page = p
      this.loadList()
    },
    onSizeChange(s) {
      this.limit = s
      this.page = 1
      this.loadList()
    },
    onSelectionChange(sel) {
      this.selections = sel
      this.allSelected = sel.length > 0 && sel.length === this.tasks.length
    },
    toggleAll() {
      this.$refs.taskTable.toggleAllSelection()
    },
    catCount(task, key) {
      var stats = task.categoryStats || []
      var c = null
      for (var i = 0; i < stats.length; i++) {
        if (stats[i].category === key) {
          c = stats[i]
          break
        }
      }
      if (!c) return '—'
      return (c.ok === undefined ? c.total : c.ok) + ' / ' + c.total
    },
    catColor(key) {
      return categoryColor(key)
    },
    resultClass(task) {
      return taskResultClass(task)
    },
    resultText(task) {
      return taskResultText(task)
    },
    openDetail(taskNo) {
      this.$emit('open-detail', taskNo)
    },
    batchExport() {
      if (!this.selections.length) {
        ElMessage.warning('请先勾选要导出的巡检任务')
        return
      }
      var that = this
      var taskNos = this.selections.map(function (x) { return x.taskNo })
      exportInspectTasks(taskNos).then(function (res) {
        if (res instanceof Blob) {
          var url = window.URL.createObjectURL(res)
          var a = document.createElement('a')
          a.href = url
          a.download = '巡检报告批量导出_' + taskNos.length + '份.zip'
          document.body.appendChild(a)
          a.click()
          document.body.removeChild(a)
          window.URL.revokeObjectURL(url)
          that.$message.success('已打包 ' + taskNos.length + ' 份报告')
        } else {
          that.$message.error('导出失败')
        }
      }).catch(function (error) {
        var data = error && error.response && error.response.data
        if (data && typeof data.text === 'function') {
          data.text().then(function (text) {
            try {
              var json = JSON.parse(text)
              that.$message.error(json.msg || '导出失败')
            } catch (e) {
              that.$message.error('导出失败')
            }
          })
        } else {
          that.$message.error('导出失败')
        }
      })
    }
  }
}
</script>
