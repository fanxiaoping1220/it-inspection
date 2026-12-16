<template>
  <div>
    <div class="detail-actions no-print">
      <el-button size="small" @click="backToList">‹ 返回列表</el-button>
      <span v-if="factories.length > 1" class="factory-switch">
        <template v-if="factories.length <= 4">
          <el-button v-for="f in factories" :key="f.code" size="small"
                     :type="detail && detail.task.factoryCode === f.code ? 'primary' : ''"
                     @click="switchDetailFactory(f.code)">{{ f.name }}</el-button>
        </template>
        <el-select v-else v-model="detailFactory" size="small" style="width: 130px" @change="switchDetailFactory">
          <el-option v-for="f in factories" :key="f.code" :label="f.name" :value="f.code"></el-option>
        </el-select>
      </span>
      <el-button size="small" type="primary" @click="exportPdf">⬇ 导出报告 PDF</el-button>
    </div>

    <el-card shadow="never" class="inspect-card report-head" v-if="detail">
      <div class="report-title">
        巡检报告
        <span :class="detail.task.errCount ? 'tag-err' : (detail.task.warnCount ? 'tag-warn' : 'tag-ok')">
          异常 {{ detail.task.errCount }} · 预警 {{ detail.task.warnCount }}
        </span>
        <span class="tag-info">定时巡检</span>
      </div>
      <div class="report-meta">
        <span>巡检任务号：<b>{{ detail.task.taskNo }}</b></span>
        <span>巡检时间：<b>{{ detail.task.inspectTime }}</b></span>
        <span>巡检人：<b>自动巡检（机器人）</b></span>
        <span>子工厂：<b>{{ detail.task.factoryName }}</b></span>
        <span>钉钉推送：<b :class="pushClass">{{ pushText }}</b></span>
      </div>
      <div class="report-meta">
        <span>巡检范围：<b>{{ scopeText }}</b></span>
      </div>
    </el-card>

    <div class="kpis" v-if="detail">
      <div class="kpi total"><div class="k">巡检对象总数</div><div class="v">{{ detail.task.totalCount }}<span class="u">项</span></div></div>
      <div class="kpi ok"><div class="k">正常</div><div class="v">{{ detail.task.okCount }}<span class="u">项</span></div></div>
      <div class="kpi warn"><div class="k">预警</div><div class="v">{{ detail.task.warnCount }}<span class="u">项</span></div></div>
      <div class="kpi err"><div class="k">异常</div><div class="v">{{ detail.task.errCount }}<span class="u">项</span></div></div>
    </div>

    <div class="alert-bar" v-if="detail">
      <span>⚠</span>
      <span>本次巡检共检查 <b>{{ detail.task.totalCount }}</b> 项：正常 <b class="ok-text">{{ detail.task.okCount }}</b> 项、预警 <b class="warn-text">{{ detail.task.warnCount }}</b> 项、异常 <b class="err-text">{{ detail.task.errCount }}</b> 项。<template v-if="badObjects">异常/预警对象：{{ badObjects }}，详见下方分类明细与结论。</template></span>
    </div>

    <el-card shadow="never" class="inspect-card" v-if="detail" v-loading="detailLoading">
      <div class="tabs-head no-print">
        <div class="tabs">
          <button v-for="(sec, i) in detail.sections" :key="sec.key" :class="{on: !expandAll && tabIndex === i}"
                  @click="clickTab(i)">{{ sec.name }}</button>
        </div>
        <el-button size="small" @click="toggleExpand">{{ expandAll ? '▤ Tab 切换' : '▦ 展开全部' }}</el-button>
      </div>

      <template v-if="!expandAll">
        <div v-if="currentSection" class="section-block">
          <div class="sec-title">
            <span>{{ currentSection.name }}</span>
            <span class="sec-sub">{{ sectionCount(currentSection) }}</span>
            <span class="sec-desc">{{ currentSection.desc }}</span>
          </div>
          <el-table :data="currentSection.items" border size="small" style="width: 100%">
            <el-table-column prop="objectName" label="对象" width="180"></el-table-column>
            <el-table-column prop="itemName" label="巡检项" width="140"></el-table-column>
            <el-table-column prop="thresholdValue" label="阈值" width="150"></el-table-column>
            <el-table-column prop="actualValue" label="实测值" width="140"></el-table-column>
            <el-table-column label="结论" width="90" align="center">
              <template #default="s"><el-tag size="small" :type="tagType(s.row.status)">{{ tagText(s.row.status) }}</el-tag></template>
            </el-table-column>
            <el-table-column prop="note" label="说明" show-overflow-tooltip></el-table-column>
          </el-table>
        </div>
      </template>
      <template v-else>
        <div v-for="sec in detail.sections" :key="sec.key" class="section-block">
          <div class="sec-title">
            <span>{{ sec.name }}</span>
            <span class="sec-sub">{{ sectionCount(sec) }}</span>
            <span class="sec-desc">{{ sec.desc }}</span>
          </div>
          <el-table :data="sec.items" border size="small" style="width: 100%">
            <el-table-column prop="objectName" label="对象" width="180"></el-table-column>
            <el-table-column prop="itemName" label="巡检项" width="140"></el-table-column>
            <el-table-column prop="thresholdValue" label="阈值" width="150"></el-table-column>
            <el-table-column prop="actualValue" label="实测值" width="140"></el-table-column>
            <el-table-column label="结论" width="90" align="center">
              <template #default="s"><el-tag size="small" :type="tagType(s.row.status)">{{ tagText(s.row.status) }}</el-tag></template>
            </el-table-column>
            <el-table-column prop="note" label="说明" show-overflow-tooltip></el-table-column>
          </el-table>
        </div>
      </template>
    </el-card>

    <el-card shadow="never" class="inspect-card" v-if="detail">
      <div class="sec-title"><span>结论与处置建议</span></div>
      <el-table :data="detail.advice" border size="small" empty-text="本次巡检各项指标均正常" style="width: 100%">
        <el-table-column label="级别" width="90" align="center">
          <template #default="s"><el-tag size="small" :type="s.row.level === '异常' ? 'danger' : 'warning'">{{ s.row.level }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="objectName" label="对象" width="180"></el-table-column>
        <el-table-column prop="problem" label="问题"></el-table-column>
        <el-table-column prop="action" label="建议动作" width="280"></el-table-column>
      </el-table>
      <div class="judge-tip">判定口径：服务正常 = supervisor RUNNING + 端口/HTTP 探活通过；设备掉线 = 最后有效数据超过约定时长，停更预警 = 超过较短阈值（可在 config.yaml 调整）。</div>
    </el-card>
  </div>
</template>

<script>
import { getInspectTaskPage, getInspectTaskDetail } from '../../api/itInspect'
import { ElMessage } from 'element-plus'
import { isInspectOk, statusTagType, statusText } from './constants'

export default {
  name: 'InspectDetail',
  props: {
    factories: { type: Array, default: function () { return [] } },
    taskNo: { type: String, default: '' }
  },
  data() {
    return {
      detail: null,
      detailLoading: false,
      detailFactory: '',
      tabIndex: 0,
      expandAll: false
    }
  },
  computed: {
    currentSection() {
      if (!this.detail || !this.detail.sections || !this.detail.sections.length) {
        return null
      }
      return this.detail.sections[Math.min(this.tabIndex, this.detail.sections.length - 1)]
    },
    scopeText() {
      if (!this.detail || !this.detail.sections) return ''
      return this.detail.sections.map(function (s) {
        return s.name + ' ' + s.items.length + ' 项'
      }).join(' / ') + '，共 ' + this.detail.sections.length + ' 类 ' + this.detail.task.totalCount + ' 项'
    },
    badObjects() {
      if (!this.detail || !this.detail.sections) return ''
      var arr = []
      this.detail.sections.forEach(function (sec) {
        sec.items.forEach(function (x) {
          if (x.status !== 'ok') arr.push(x.objectName)
        })
      })
      return arr.join('、')
    },
    pushText() {
      if (!this.detail || !this.detail.task) return ''
      var status = this.detail.task.pushStatus
      if (status === 'SUCCESS') return '成功 ' + (this.detail.task.pushTime || '')
      if (status === 'PENDING') return '待推送'
      return '失败' + (this.detail.task.pushError ? '：' + this.detail.task.pushError : '')
    },
    pushClass() {
      if (!this.detail || !this.detail.task) return ''
      var status = this.detail.task.pushStatus
      if (status === 'SUCCESS') return 'ok-text'
      if (status === 'PENDING') return 'warn-text'
      return 'err-text'
    }
  },
  created() {
    this.loadDetail(this.taskNo)
  },
  watch: {
    taskNo(val) {
      if (val) {
        this.loadDetail(val)
      }
    }
  },
  methods: {
    ok(res) {
      return isInspectOk(res)
    },
    loadDetail(taskNo) {
      var that = this
      this.detailLoading = true
      getInspectTaskDetail(taskNo).then(function (res) {
        that.detailLoading = false
        if (that.ok(res) && res.data) {
          that.detail = res.data
          that.tabIndex = 0
          that.expandAll = false
          that.detailFactory = res.data.task.factoryCode
        } else {
          that.$message.error((res && res.msg) || '巡检报告不存在')
        }
      }).catch(function () {
        that.detailLoading = false
        that.$message.error('巡检报告加载失败')
      })
    },
    switchDetailFactory(code) {
      var that = this
      // 切到该子工厂最近一次任务
      getInspectTaskPage({ factoryCode: code, page: 1, limit: 1 }).then(function (res) {
        if (that.ok(res) && res.data && res.data.list && res.data.list.length) {
          that.loadDetail(res.data.list[0].taskNo)
        } else {
          that.$message.info('该子工厂暂无巡检记录')
        }
      }).catch(function () {
        that.$message.error('巡检记录加载失败')
      })
    },
    clickTab(i) {
      this.tabIndex = i
      this.expandAll = false
    },
    toggleExpand() {
      this.expandAll = !this.expandAll
    },
    sectionCount(sec) {
      var total = sec.items.length
      var ok = 0, warn = 0, err = 0
      sec.items.forEach(function (x) {
        if (x.status === 'err') err++
        else if (x.status === 'warn') warn++
        else ok++
      })
      return '共 ' + total + ' 项 · 正常 ' + ok + ' · 预警 ' + warn + ' · 异常 ' + err
    },
    tagType(status) {
      return statusTagType(status)
    },
    tagText(status) {
      return statusText(status)
    },
    exportPdf() {
      var wasExpanded = this.expandAll
      var that = this
      this.expandAll = true
      this.$nextTick(function () {
        setTimeout(function () {
          window.print()
          that.expandAll = wasExpanded
        }, 100)
      })
    },
    backToList() {
      this.$emit('back')
    }
  }
}
</script>
