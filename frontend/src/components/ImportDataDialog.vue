<template>
  <el-dialog
    :model-value="visible"
    title="导入数据"
    width="520px"
    :close-on-click-modal="false"
    @update:model-value="$emit('update:visible', $event)"
  >
    <div class="import-body">
      <el-form label-position="top">
        <el-form-item label="导入类型">
          <el-select v-model="importType" placeholder="请选择导入的数据类型" style="width:100%" @change="handleTypeChange">
            <el-option label="车辆数据" value="vehicle" />
            <el-option label="人口数据" value="population" />
            <el-option label="驾证数据" value="driver_license" />
          </el-select>
        </el-form-item>
        <el-form-item label="选择Excel文件">
          <el-upload
            ref="uploadRef"
            drag
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            accept=".xlsx,.xls"
            :key="uploadKey"
          >
            <div class="upload-text">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <div>拖拽文件到此处，或 <em>点击选择</em></div>
              <div class="upload-hint">支持 .xlsx / .xls 格式</div>
            </div>
          </el-upload>
        </el-form-item>
      </el-form>
      <div v-if="uploading" class="progress-bar">
        <div class="progress-indeterminate">
          <span class="progress-dot"></span>
          <span class="progress-text">{{ progressText }}</span>
        </div>
      </div>
    </div>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :disabled="!selectedFile" :loading="uploading" @click="handleUpload">
        开始导入
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const props = defineProps({ visible: Boolean })
const emit = defineEmits(['update:visible', 'success'])

const visible = ref(props.visible)
watch(() => props.visible, v => visible.value = v)
watch(visible, v => emit('update:visible', v))

const uploadRef = ref(null)
const importType = ref('vehicle')
const selectedFile = ref(null)
const uploading = ref(false)
const progressText = ref('')
const uploadKey = ref(0)

const handleTypeChange = () => {
  selectedFile.value = null
  uploadKey.value++
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleUpload = async () => {
  if (!selectedFile.value || !importType.value) return
  uploading.value = true
  progressText.value = '正在读取文件...'

  const formData = new FormData()
  formData.append('file', selectedFile.value)
  formData.append('import_type', importType.value)

  try {
    progressText.value = '正在解析并导入数据...'
    const { data } = await axios.post('/api/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000,
    })
    progressText.value = `导入完成，共 ${data.record_count} 条记录`
    ElMessage.success(`导入成功，共 ${data.record_count} 条记录`)
    emit('success')
    visible.value = false
    selectedFile.value = null
  } catch (e) {
    ElMessage.error('导入失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    uploading.value = false
    progressText.value = ''
  }
}
</script>

<style scoped>
.import-body {
  padding: 8px 0;
}
.upload-text {
  padding: 30px 20px;
  text-align: center;
}
.upload-icon {
  font-size: 48px;
  color: #6484a4;
  margin-bottom: 12px;
}
.upload-hint {
  color: #6484a4;
  font-size: 12px;
  margin-top: 8px;
}
.progress-bar {
  margin-top: 16px;
}
.progress-indeterminate {
  display: flex;
  align-items: center;
  gap: 12px;
}
.progress-dot {
  width: 16px;
  height: 16px;
  border: 2px solid #00d4ff;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin {
  to { transform: rotate(360deg); }
}
.progress-text {
  color: #e2e8f0;
  font-size: 13px;
}
</style>
