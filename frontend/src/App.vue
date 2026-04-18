<template>
  <div class="app-container">
    <!-- 顶部标题栏 -->
    <header class="app-header">
      <div class="header-left">
        <div class="logo-icon"></div>
        <h1>车辆人口驾驶证关联分析系统</h1>
      </div>
      <div class="header-actions">
        <el-button color="#10b981" @click="showImportDialog = true" class="action-btn">
          <el-icon><Upload /></el-icon> 导入数据
        </el-button>
        <el-button color="#f59e0b" @click="showExportDialog = true" class="action-btn">
          <el-icon><Download /></el-icon> 导出数据
        </el-button>
        <el-button @click="showLogDialog = true" class="action-btn">
          <el-icon><List /></el-icon> 导入日志
        </el-button>
        <el-button color="#ef4444" @click="handleClearData" class="action-btn" style="color:#fff">
          <el-icon><Delete /></el-icon> 清空数据
        </el-button>
      </div>
    </header>

    <!-- 搜索区域 -->
    <div class="search-panel">
      <div class="search-row">
        <el-input
          v-model="searchForm.keyword"
          placeholder="输入姓名/身份证号/车牌/手机号/VIN 快速搜索"
          clearable
          style="width: 360px"
          @keyup.enter="handleSearch"
          class="search-input"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="toggleAdvanced">
          {{ showAdvanced ? '收起' : '高级筛选' }}
          <el-icon><ArrowDown v-if="!showAdvanced" /><ArrowUp v-else /></el-icon>
        </el-button>
      </div>

      <!-- 高级筛选 -->
      <div v-show="showAdvanced" class="advanced-panel">
        <div class="filter-grid">
          <div class="filter-item">
            <label>姓名</label>
            <el-input v-model="searchForm.name" placeholder="模糊搜索" clearable />
          </div>
          <div class="filter-item">
            <label>身份证号</label>
            <el-input v-model="searchForm.id_card" placeholder="支持模糊" clearable />
          </div>
          <div class="filter-item">
            <label>性别</label>
            <el-select v-model="searchForm.gender" placeholder="全部" clearable style="width:100%">
              <el-option label="男" value="男" />
              <el-option label="女" value="女" />
            </el-select>
          </div>
          <div class="filter-item">
            <label>车牌号</label>
            <el-input v-model="searchForm.plate_number" placeholder="模糊搜索" clearable />
          </div>
          <div class="filter-item">
            <label>车辆品牌</label>
            <el-input v-model="searchForm.vehicle_brand" placeholder="模糊搜索" clearable />
          </div>
          <div class="filter-item">
            <label>年龄范围</label>
            <div class="age-range">
              <el-input-number v-model="searchForm.age_min" :min="0" :max="150" placeholder="最小" />
              <span class="age-sep">-</span>
              <el-input-number v-model="searchForm.age_max" :min="0" :max="150" placeholder="最大" />
            </div>
          </div>
          <div class="filter-item">
            <label>名下车辆数</label>
            <div class="age-range">
              <el-input-number v-model="searchForm.vehicle_count_min" :min="0" placeholder="最小" />
              <span class="age-sep">-</span>
              <el-input-number v-model="searchForm.vehicle_count_max" :min="0" placeholder="最大" />
            </div>
          </div>
        </div>
        <div class="filter-actions">
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </div>
      </div>
    </div>

    <!-- 数据表格 -->
    <div class="table-panel">
      <!-- 表格工具栏 -->
      <div class="table-toolbar">
        <div class="toolbar-left">
          <span class="selected-count" v-if="selectedRows.length > 0">
            已选择 {{ selectedRows.length }} 条记录
          </span>
        </div>
        <div class="toolbar-right">
          <el-button type="primary" @click="showBatchExport = true" :disabled="selectedRows.length === 0">
            <el-icon><Download /></el-icon> 批量导出
          </el-button>
        </div>
      </div>

      <el-table
        :data="tableData"
        v-loading="loading"
        border
        @row-dblclick="openPersonDetail"
        max-height="600"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="id_card" label="身份证号" width="190" />
        <el-table-column prop="gender" label="性别" width="60" />
        <el-table-column prop="birth_date" label="出生日期" width="110" />
        <el-table-column prop="nation" label="民族" width="70" />
        <el-table-column prop="education" label="学历" width="80" />
        <el-table-column prop="phone" label="联系电话" width="140" show-overflow-tooltip />
        <el-table-column prop="address" label="地址" min-width="200" show-overflow-tooltip />
        <el-table-column prop="employer" label="从业单位" width="160" show-overflow-tooltip />

        <!-- 驾证信息 -->
        <el-table-column label="驾证" width="200">
          <template #default="{ row }">
            <div class="cell-summary">
              <template v-if="row.has_license">
                <span class="summary-text">{{ row.license_type || '-' }} / {{ row.license_status || '-' }}</span>
                <el-button type="primary" link size="small" @click.stop="openLicenseDetail(row)">查看</el-button>
              </template>
              <span v-else class="empty-text">无</span>
            </div>
          </template>
        </el-table-column>

        <!-- 名下车辆 - 可点击查看所有车辆 -->
        <el-table-column label="名下车辆" width="100" align="center">
          <template #default="{ row }">
            <span
              v-if="row.vehicle_count > 0"
              class="clickable-count"
              @click.stop="openVehicleDetail(row)"
            >{{ row.vehicle_count }}辆</span>
            <span v-else class="empty-text">0辆</span>
          </template>
        </el-table-column>

        <!-- 家属信息 -->
        <el-table-column prop="family_summary" label="家属" min-width="200" show-overflow-tooltip />

        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openPersonDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-bar">
        <el-pagination
          layout="total, prev, pager, next"
          :total="total"
          v-model:current-page="searchForm.page"
          :page-size="searchForm.page_size"
          @current-change="handlePageChange"
        />
      </div>
    </div>

    <!-- 人员详情弹窗 -->
    <PersonDetailDialog
      v-model:visible="showPersonDialog"
      :person-data="currentPerson"
    />

    <!-- 导入数据弹窗 -->
    <ImportDataDialog v-model:visible="showImportDialog" @success="handleImportSuccess" />

    <!-- 导出数据弹窗 -->
    <ExportDataDialog v-model:visible="showExportDialog" />

    <!-- 导入日志弹窗 -->
    <ImportLogDialog v-model:visible="showLogDialog" />

    <!-- 批量导出弹窗 -->
    <el-dialog
      v-model="showBatchExport"
      title="批量导出数据"
      width="500px"
      :close-on-click-modal="false"
      class="batch-export-dialog"
    >
      <div class="batch-export-body">
        <p class="export-desc">共选择 <strong>{{ selectedRows.length }}</strong> 条记录，请选择要导出的字段：</p>
        <el-checkbox
          :model-value="allFieldsSelected"
          :indeterminate="someFieldsSelected && !allFieldsSelected"
          @change="toggleAllFields"
          class="select-all-check"
        >
          全选
        </el-checkbox>
        <div class="field-grid">
          <el-checkbox
            v-for="field in exportFields"
            :key="field.key"
            v-model="field.checked"
            :disabled="field.disabled"
          >
            {{ field.label }}
          </el-checkbox>
        </div>
      </div>
      <template #footer>
        <el-button @click="showBatchExport = false">取消</el-button>
        <el-button type="primary" @click="handleBatchExport" :loading="batchExporting">
          <el-icon><Download /></el-icon> 导出 Excel
        </el-button>
      </template>
    </el-dialog>

    <!-- 驾证详情弹窗 -->
    <el-dialog v-model="showLicenseDialog" title="驾证详情" width="600px" :close-on-click-modal="false">
      <div v-if="licenseDetail" class="detail-content">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="姓名">{{ licenseDetail.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证明号码">{{ licenseDetail.id_card || '-' }}</el-descriptions-item>
          <el-descriptions-item label="准驾车型">{{ licenseDetail.license_type || '-' }}</el-descriptions-item>
          <el-descriptions-item label="证芯编号">{{ licenseDetail.core_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="初次领证日期">{{ licenseDetail.first_issue_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="出生日期">{{ licenseDetail.d_birth_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾证期限">{{ licenseDetail.valid_period || '-' }}</el-descriptions-item>
          <el-descriptions-item label="手机号码">{{ licenseDetail.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证明名称">{{ licenseDetail.id_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="实习期标记">{{ licenseDetail.intern_flag || '-' }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ licenseDetail.gender || '-' }}</el-descriptions-item>
          <el-descriptions-item label="校车资格">{{ licenseDetail.school_bus_qual || '-' }}</el-descriptions-item>
          <el-descriptions-item label="行政区划">{{ licenseDetail.admin_region || '-' }}</el-descriptions-item>
          <el-descriptions-item label="有效期始">{{ licenseDetail.valid_start || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾证状态">{{ licenseDetail.status || '-' }}</el-descriptions-item>
          <el-descriptions-item label="累积记分">{{ licenseDetail.points ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="初次发证机关">{{ licenseDetail.first_issue_org || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发证机关">{{ licenseDetail.issue_org || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发证日期">{{ licenseDetail.issue_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾驶人来源">{{ licenseDetail.driver_source || '-' }}</el-descriptions-item>
          <el-descriptions-item label="下一清分日期">{{ licenseDetail.next_clear_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="下一审验日期">{{ licenseDetail.next_verify_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审验有效期止">{{ licenseDetail.verify_valid_end || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学习通知日期">{{ licenseDetail.study_notify_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ licenseDetail.update_time || '-' }}</el-descriptions-item>
          <el-descriptions-item label="档案编号">{{ licenseDetail.file_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="登记住所" :span="2">{{ licenseDetail.reg_address || '-' }}</el-descriptions-item>
          <el-descriptions-item label="联系住所" :span="2">{{ licenseDetail.address || '-' }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ licenseDetail.contact_phone || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <!-- 车辆详情弹窗 -->
    <el-dialog v-model="showVehicleDialog" :title="'车辆信息（' + (vehicleList.length || 0) + '辆）'" width="95%" :close-on-click-modal="false">
      <div v-if="vehicleList.length" class="detail-content">
        <el-table :data="vehicleList" border size="small" stripe>
          <el-table-column prop="plate_number" label="车牌号" width="130" />
          <el-table-column prop="brand" label="品牌" width="120" />
          <el-table-column prop="model" label="型号" width="150" />
          <el-table-column prop="color" label="颜色" width="80" />
          <el-table-column prop="status" label="状态" width="100" />
          <el-table-column prop="plate_type" label="号牌种类" width="120" />
          <el-table-column prop="vin" label="VIN" width="170" />
          <el-table-column prop="engine_no" label="发动机号" width="120" />
          <el-table-column prop="operation_type" label="营运类型" width="100" />
          <el-table-column prop="vehicle_usage" label="车辆用途" width="100" />
          <el-table-column prop="energy_type" label="油电类型" width="100" />
          <el-table-column prop="vehicle_type" label="车辆类型" width="120" />
          <el-table-column prop="displacement" label="排量" width="80" />
          <el-table-column prop="vehicle_source" label="来源" width="80" />
          <el-table-column prop="address" label="住所地址" width="200" show-overflow-tooltip />
          <el-table-column prop="reg_date" label="登记日期" width="120" />
          <el-table-column prop="insurance_expire_date" label="保险到期" width="120" />
        </el-table>
      </div>
      <el-empty v-else description="无车辆记录" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import axios from 'axios'
import PersonDetailDialog from './components/PersonDetailDialog.vue'
import ImportDataDialog from './components/ImportDataDialog.vue'
import ExportDataDialog from './components/ExportDataDialog.vue'
import ImportLogDialog from './components/ImportLogDialog.vue'

import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const showAdvanced = ref(false)
const showPersonDialog = ref(false)
const showImportDialog = ref(false)
const showExportDialog = ref(false)
const showLogDialog = ref(false)
const showLicenseDialog = ref(false)
const showVehicleDialog = ref(false)
const showBatchExport = ref(false)
const currentPerson = ref(null)
const licenseDetail = ref(null)
const vehicleList = ref([])
const clearConfirmStep = ref(0)
const selectedRows = ref([])
const batchExporting = ref(false)

// 导出字段配置
const exportFields = ref([
  { key: 'name', label: '姓名', checked: true, disabled: false },
  { key: 'id_card', label: '身份证号', checked: true, disabled: false },
  { key: 'gender', label: '性别', checked: true, disabled: false },
  { key: 'birth_date', label: '出生日期', checked: true, disabled: false },
  { key: 'nation', label: '民族', checked: true, disabled: false },
  { key: 'education', label: '学历', checked: true, disabled: false },
  { key: 'phone', label: '联系电话', checked: true, disabled: false },
  { key: 'address', label: '地址', checked: true, disabled: false },
  { key: 'employer', label: '从业单位', checked: true, disabled: false },
  { key: 'license_type', label: '准驾车型', checked: true, disabled: false },
  { key: 'license_status', label: '驾驶证状态', checked: true, disabled: false },
  { key: 'vehicle_count', label: '车辆数', checked: true, disabled: false },
  { key: 'plate_number', label: '车牌号', checked: true, disabled: false },
  { key: 'vehicle_brand', label: '车辆品牌', checked: true, disabled: false },
])

const allFieldsSelected = computed({
  get: () => exportFields.value.every(f => f.checked),
  set: (val) => exportFields.value.forEach(f => { if (!f.disabled) f.checked = val })
})

const someFieldsSelected = computed(() => exportFields.value.some(f => f.checked && !f.disabled))

const toggleAllFields = (val) => {
  exportFields.value.forEach(f => { if (!f.disabled) f.checked = val })
}

const searchForm = reactive({
  keyword: '',
  name: '',
  id_card: '',
  gender: '',
  plate_number: '',
  vehicle_brand: '',
  age_min: null,
  age_max: null,
  vehicle_count_min: null,
  vehicle_count_max: null,
  page: 1,
  page_size: 20,
})

const handleSearch = async () => {
  loading.value = true
  try {
    const params = {}
    Object.keys(searchForm).forEach(k => {
      if (searchForm[k] !== '' && searchForm[k] !== null && k !== 'page') {
        params[k] = searchForm[k]
      }
    })
    params.page = searchForm.page
    const { data } = await axios.get('/api/search', { params })
    tableData.value = data.items
    total.value = data.total
  } catch (e) {
    console.error('Search failed:', e)
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  Object.keys(searchForm).forEach(k => {
    if (k === 'page') searchForm[k] = 1
    else if (k === 'page_size') searchForm[k] = 20
    else searchForm[k] = ''
    searchForm.age_min = null
    searchForm.age_max = null
    searchForm.vehicle_count_min = null
    searchForm.vehicle_count_max = null
  })
  handleSearch()
}

const toggleAdvanced = () => {
  showAdvanced.value = !showAdvanced.value
}

const handlePageChange = (page) => {
  searchForm.page = page
  handleSearch()
}

const handleSelectionChange = (selection) => {
  selectedRows.value = selection.map(row => row.id_card)
}

const handleBatchExport = async () => {
  const selectedFields = exportFields.value.filter(f => f.checked).map(f => f.key)
  if (selectedFields.length === 0) {
    ElMessage.warning('请至少选择一个字段')
    return
  }
  batchExporting.value = true
  try {
    const { data } = await axios.post('/api/export/batch', {
      id_cards: selectedRows.value,
      fields: selectedFields,
    }, {
      responseType: 'blob'
    })
    const url = window.URL.createObjectURL(new Blob([data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `batch_export_${new Date().toISOString().split('T')[0]}.xlsx`)
    document.body.appendChild(link)
    link.click()
    link.remove()
    ElMessage.success('导出成功')
    showBatchExport.value = false
  } catch (e) {
    console.error('Batch export failed:', e)
    ElMessage.error('导出失败')
  } finally {
    batchExporting.value = false
  }
}

const openPersonDetail = async (row) => {
  try {
    const { data } = await axios.get(`/api/person/${row.id_card}`)
    currentPerson.value = data
    showPersonDialog.value = true
  } catch (e) {
    console.error('Failed to get person detail:', e)
  }
}

const handleImportSuccess = () => {
  handleSearch()
}

const handleClearData = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清空所有数据吗？此操作将删除车辆、人口、驾证和导入日志的所有记录，且不可恢复！',
      '第一次确认',
      { confirmButtonText: '继续清空', cancelButtonText: '取消', type: 'warning' }
    )
  } catch { return }

  try {
    const { value } = await ElMessageBox.prompt(
      '请输入 "清空" 二字以确认操作',
      '第二次确认',
      {
        confirmButtonText: '确定清空',
        cancelButtonText: '取消',
        inputPlaceholder: '请输入清空',
        inputType: 'text',
        inputValidator: (v) => v !== '清空' ? '必须输入 "清空" 才能继续' : true,
      }
    )
    if (value !== '清空') return
  } catch { return }

  try {
    await axios.delete('/api/clear-data')
    ElMessage.success('所有数据已清空')
    handleSearch()
  } catch (e) {
    ElMessage.error('清空数据失败')
  }
}

const openLicenseDetail = async (row) => {
  try {
    const { data } = await axios.get(`/api/person/${row.id_card}`)
    if (!data.driver_info) {
      ElMessage.warning('暂无驾证信息')
      return
    }
    licenseDetail.value = {
      name: data.person_info?.name || '-',
      id_card: row.id_card,
      ...data.driver_info,
    }
    showLicenseDialog.value = true
  } catch (e) {
    ElMessage.error('获取驾证详情失败')
  }
}

const openVehicleDetail = async (row) => {
  try {
    const { data } = await axios.get(`/api/person/${row.id_card}`)
    vehicleList.value = data.vehicles || []
    showVehicleDialog.value = true
  } catch (e) {
    ElMessage.error('获取车辆信息失败')
  }
}

onMounted(() => {
  handleSearch()
})
</script>

<style scoped>
.app-container {
  min-height: 100vh;
  background: #0b1425;
}

.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 60px;
  background: #16243d;
  border-bottom: 1px solid #263e60;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  width: 32px;
  height: 32px;
  background: #00d4ff;
  border-radius: 6px;
}

.header-left h1 {
  color: #00d4ff;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.action-btn :deep(.el-icon) {
  margin-right: 4px;
}

.search-panel {
  padding: 16px 24px;
  background: #16243d;
  margin: 16px;
  border-radius: 8px;
  border: 1px solid #263e60;
}

.search-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.advanced-panel {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #263e60;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.filter-item label {
  display: block;
  color: #6484a4;
  font-size: 12px;
  margin-bottom: 4px;
}

.age-range {
  display: flex;
  align-items: center;
  gap: 8px;
}

.age-sep {
  color: #6484a4;
}

.filter-actions {
  margin-top: 16px;
  display: flex;
  gap: 12px;
}

.table-panel {
  padding: 16px 24px;
  margin: 0 16px 16px;
  background: #16243d;
  border-radius: 8px;
  border: 1px solid #263e60;
}

.table-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.selected-count {
  color: #00d4ff;
  font-size: 14px;
  font-weight: 500;
}

.toolbar-right {
  display: flex;
  gap: 12px;
}

.pagination-bar {
  display: flex;
  justify-content: flex-end;
  padding-top: 16px;
}

.empty-text {
  color: #6484a4;
  font-size: 12px;
}

.clickable-count {
  color: #00d4ff;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  text-decoration: underline;
}

.clickable-count:hover {
  color: #40e0ff;
}

/* 批量导出弹窗 */
.batch-export-dialog :deep(.el-dialog__body) {
  padding: 20px;
}

.batch-export-body {
  min-height: 200px;
}

.export-desc {
  color: #8ba0b9;
  margin-bottom: 16px;
  font-size: 14px;
}

.export-desc strong {
  color: #00d4ff;
}

.select-all-check {
  display: block;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #263e60;
  color: #e2e8f0;
}

.field-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.field-grid :deep(.el-checkbox) {
  color: #e2e8f0;
}
</style>
