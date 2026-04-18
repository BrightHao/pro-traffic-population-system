<template>
  <el-dialog
    :model-value="visible"
    title="导入日志"
    width="720px"
    :close-on-click-modal="false"
    @update:model-value="$emit('update:visible', $event)"
  >
    <!-- 统计卡片 -->
    <div class="stats-row" v-if="stats">
      <el-card shadow="never" class="stat-card">
        <div class="stat-num">{{ stats.vehicle_records }}</div>
        <div class="stat-label">车辆记录</div>
      </el-card>
      <el-card shadow="never" class="stat-card">
        <div class="stat-num">{{ stats.population_records }}</div>
        <div class="stat-label">人口记录</div>
      </el-card>
      <el-card shadow="never" class="stat-card">
        <div class="stat-num">{{ stats.driver_license_records }}</div>
        <div class="stat-label">驾证记录</div>
      </el-card>
      <el-card shadow="never" class="stat-card">
        <div class="stat-num">{{ stats.total_imports }}</div>
        <div class="stat-label">导入次数</div>
      </el-card>
    </div>

    <!-- 日志表格 -->
    <el-select v-model="filterType" placeholder="全部类型" clearable class="log-filter" @change="fetchLogs">
      <el-option label="车辆" value="vehicle" />
      <el-option label="人口" value="population" />
      <el-option label="驾证" value="driver_license" />
    </el-select>

    <el-table :data="logs" border size="small">
      <el-table-column prop="filename" label="文件名" min-width="200" show-overflow-tooltip />
      <el-table-column prop="import_type" label="类型" width="100">
        <template #default="{ row }">
          {{ typeLabel(row.import_type) }}
        </template>
      </el-table-column>
      <el-table-column prop="record_count" label="记录数" width="100" align="center" />
      <el-table-column prop="import_time" label="导入时间" width="180" />
    </el-table>

    <div class="pagination-bar">
      <el-pagination
        layout="total, prev, pager, next"
        :total="total"
        v-model:current-page="page"
        :page-size="pageSize"
        @current-change="fetchLogs"
      />
    </div>
  </el-dialog>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import axios from 'axios'

const props = defineProps({ visible: Boolean })
const emit = defineEmits(['update:visible'])

const visible = ref(props.visible)
watch(() => props.visible, v => visible.value = v)
watch(visible, v => emit('update:visible', v))

const stats = ref(null)
const logs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const filterType = ref('')

const typeLabel = (t) => {
  const map = { vehicle: '车辆', population: '人口', driver_license: '驾证' }
  return map[t] || t
}

const fetchLogs = async () => {
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (filterType.value) params.import_type = filterType.value
    const { data } = await axios.get('/api/logs', { params })
    logs.value = data.items
    total.value = data.total
  } catch (e) {
    console.error('Failed to fetch logs:', e)
  }
}

const fetchStats = async () => {
  try {
    const { data } = await axios.get('/api/logs/stats')
    stats.value = data
  } catch (e) {
    console.error('Failed to fetch stats:', e)
  }
}

onMounted(() => {
  if (props.visible) {
    fetchLogs()
    fetchStats()
  }
})

watch(visible, (v) => {
  if (v) {
    fetchLogs()
    fetchStats()
  }
})
</script>

<style scoped>
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}
.stat-card {
  text-align: center;
  background: #0b1425 !important;
  border-color: #263e60 !important;
}
.stat-card :deep(.el-card__body) {
  padding: 12px;
}
.stat-num {
  font-size: 22px;
  font-weight: 700;
  color: #00d4ff;
}
.stat-label {
  font-size: 12px;
  color: #6484a4;
  margin-top: 4px;
}
.log-filter {
  margin-bottom: 12px;
  width: 180px;
}
.pagination-bar {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
