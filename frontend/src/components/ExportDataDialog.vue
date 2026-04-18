<template>
  <el-dialog
    :model-value="visible"
    title="导出数据"
    width="420px"
    :close-on-click-modal="false"
    @update:model-value="$emit('update:visible', $event)"
  >
    <div class="export-body">
      <p class="export-desc">选择要导出的数据类型，将下载完整Excel文件。</p>
      <div class="export-options">
        <el-button
          type="primary"
          @click="handleExport('union')"
          :loading="exporting === 'union'"
          class="export-btn union-btn"
        >
          <el-icon><Document /></el-icon>
          导出关联总表（含驾证/车辆/家属）
        </el-button>
        <el-divider style="margin: 8px 0; border-color: #263e60" />
        <el-button
          v-for="opt in options"
          :key="opt.type"
          @click="handleExport(opt.type)"
          :loading="exporting === opt.type"
          class="export-btn"
        >
          <el-icon><Document /></el-icon>
          {{ opt.label }}
        </el-button>
      </div>
    </div>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({ visible: Boolean })
const emit = defineEmits(['update:visible'])

const visible = ref(props.visible)
watch(() => props.visible, v => visible.value = v)
watch(visible, v => emit('update:visible', v))

const exporting = ref('')

const options = [
  { type: 'vehicle', label: '导出车辆数据' },
  { type: 'population', label: '导出人口数据' },
  { type: 'driver_license', label: '导出驾证数据' },
]

const handleExport = async (type) => {
  exporting.value = type
  try {
    const res = await fetch(`/api/export/${type}`, { method: 'GET' })
    const blob = await res.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `export_${type}.xlsx`
    a.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
    visible.value = false
  } catch (e) {
    ElMessage.error('导出失败')
  } finally {
    exporting.value = ''
  }
}
</script>

<style scoped>
.export-desc {
  color: #8ba0b9;
  margin-bottom: 16px;
  font-size: 13px;
}
.export-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.export-btn {
  width: 100%;
  text-align: left;
  padding: 12px 16px;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
