<template>
  <div class="inspect-page">
    <inspect-list v-if="view === 'list' && factoriesLoaded"
                  :factories="factories"
                  @open-detail="openDetail"></inspect-list>
    <inspect-detail v-else-if="view === 'detail' && factoriesLoaded"
                    :factories="factories"
                    :task-no="taskNo"
                    @back="backToList"></inspect-detail>
  </div>
</template>

<script>
import InspectList from './list.vue'
import InspectDetail from './detail.vue'
import { getInspectFactories } from '../../api/itInspect'
import { isInspectOk } from './constants'
import { ElMessage } from 'element-plus'

export default {
  name: 'itInspect',
  components: {
    InspectList,
    InspectDetail
  },
  data() {
    return {
      view: 'list',
      factories: [],
      factoriesLoaded: false,
      taskNo: ''
    }
  },
  created() {
    const query = new URLSearchParams(window.location.search)
    if (query.get('taskNo')) {
      this.view = 'detail'
      this.taskNo = query.get('taskNo')
    }
    this.loadFactories()
  },
  methods: {
    loadFactories() {
      var that = this
      getInspectFactories().then(function (res) {
        that.factories = isInspectOk(res) ? (res.data || []) : []
      }).catch(function () {
        that.factories = []
        ElMessage.error('子工厂列表加载失败')
      }).then(function () {
        that.factoriesLoaded = true
      })
    },
    openDetail(taskNo) {
      this.view = 'detail'
      this.taskNo = taskNo
      const url = new URL(window.location.href)
      url.searchParams.set('taskNo', taskNo)
      window.history.replaceState(null, '', url.toString())
      window.scrollTo(0, 0)
    },
    backToList() {
      this.view = 'list'
      this.taskNo = ''
      const url = new URL(window.location.href)
      url.searchParams.delete('taskNo')
      window.history.replaceState(null, '', url.toString())
      window.scrollTo(0, 0)
    }
  }
}
</script>

<style src="./itInspect.css"></style>
