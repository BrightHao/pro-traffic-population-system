<template>
  <el-dialog
    :model-value="visible"
    title="人员主页"
    width="95%"
    :close-on-click-modal="false"
    class="person-detail-dialog"
    @update:model-value="$emit('update:visible', $event)"
  >
    <div v-if="data && (data.person_info || data.vehicles?.length || data.driver_info)" class="detail-content">

      <!-- 基本信息 -->
      <div class="section">
        <div class="section-title"><span>基本信息</span></div>
        <el-descriptions :column="4" border size="small" v-if="data.person_info">
          <el-descriptions-item label="姓名">{{ data.person_info.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ data.person_info.gender || '-' }}</el-descriptions-item>
          <el-descriptions-item label="年龄">{{ data.person_info.age ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证号">{{ data.person_info.id_card || '-' }}</el-descriptions-item>
          <el-descriptions-item label="出生日期">{{ data.person_info.birth_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="民族">{{ data.person_info.nation || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学历">{{ data.person_info.education || '-' }}</el-descriptions-item>
          <el-descriptions-item label="婚姻状况">{{ data.person_info.marital_status || '-' }}</el-descriptions-item>
          <el-descriptions-item label="从业单位">{{ data.person_info.employer || '-' }}</el-descriptions-item>
          <el-descriptions-item label="户口性质">{{ data.person_info.household_type || '-' }}</el-descriptions-item>
          <el-descriptions-item label="所属派出所">{{ data.person_info.police_station || '-' }}</el-descriptions-item>
          <el-descriptions-item label="籍贯">{{ data.person_info.native_place || '-' }}</el-descriptions-item>
          <el-descriptions-item label="住址" :span="4">{{ data.person_info.address || '-' }}</el-descriptions-item>
        </el-descriptions>
        <div v-else class="empty-section"><el-empty description="无人口基础信息记录" :image-size="40" /></div>
      </div>

      <!-- 联系方式 -->
      <div class="section" v-if="data.phones?.length || data.addresses?.length">
        <div class="section-title"><span>联系方式</span></div>
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="电话号码">
            <span v-if="data.phones?.length">{{ data.phones.join('、') }}</span>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="关联地址">
            <span v-if="data.addresses?.length">{{ data.addresses.join('；') }}</span>
            <span v-else>-</span>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 驾证信息 -->
      <div class="section" v-if="data.driver_info">
        <div class="section-title"><span>驾证信息</span></div>
        <el-descriptions :column="4" border size="small">
          <el-descriptions-item label="姓名">{{ data.driver_info.name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ data.driver_info.gender || '-' }}</el-descriptions-item>
          <el-descriptions-item label="出生日期">{{ data.driver_info.d_birth_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证明号码">{{ data.driver_info.id_card || '-' }}</el-descriptions-item>
          <el-descriptions-item label="准驾车型">{{ data.driver_info.license_type || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾证状态">{{ data.driver_info.status || '-' }}</el-descriptions-item>
          <el-descriptions-item label="累积记分">{{ data.driver_info.points ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="证芯编号">{{ data.driver_info.core_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="初次领证日期">{{ data.driver_info.first_issue_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发证日期">{{ data.driver_info.issue_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="有效期始">{{ data.driver_info.valid_start || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾证期限">{{ data.driver_info.valid_period || '-' }}</el-descriptions-item>
          <el-descriptions-item label="初次发证机关">{{ data.driver_info.first_issue_org || '-' }}</el-descriptions-item>
          <el-descriptions-item label="发证机关">{{ data.driver_info.issue_org || '-' }}</el-descriptions-item>
          <el-descriptions-item label="身份证明名称">{{ data.driver_info.id_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="档案编号">{{ data.driver_info.file_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="手机号码">{{ data.driver_info.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ data.driver_info.contact_phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="实习期标记">{{ data.driver_info.intern_flag || '-' }}</el-descriptions-item>
          <el-descriptions-item label="校车资格">{{ data.driver_info.school_bus_qual || '-' }}</el-descriptions-item>
          <el-descriptions-item label="行政区划">{{ data.driver_info.admin_region || '-' }}</el-descriptions-item>
          <el-descriptions-item label="驾驶人来源">{{ data.driver_info.driver_source || '-' }}</el-descriptions-item>
          <el-descriptions-item label="下一清分日期">{{ data.driver_info.next_clear_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="下一审验日期">{{ data.driver_info.next_verify_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审验有效期止">{{ data.driver_info.verify_valid_end || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学习通知日期">{{ data.driver_info.study_notify_date || '-' }}</el-descriptions-item>
          <el-descriptions-item label="更新时间">{{ data.driver_info.update_time || '-' }}</el-descriptions-item>
          <el-descriptions-item label="登记住所" :span="2">{{ data.driver_info.reg_address || '-' }}</el-descriptions-item>
          <el-descriptions-item label="联系住所" :span="2">{{ data.driver_info.address || '-' }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 车辆信息 -->
      <div class="section" v-if="data.vehicles && data.vehicles.length">
        <div class="section-title"><span>车辆信息 ({{ data.vehicles.length }}辆)</span></div>
        <el-table :data="data.vehicles" border size="small" class="detail-table">
          <el-table-column prop="plate_number" label="车牌号" width="130" />
          <el-table-column prop="plate_type" label="号牌种类" width="120" />
          <el-table-column prop="brand" label="品牌" width="100" />
          <el-table-column prop="model" label="型号" width="120" />
          <el-table-column prop="color" label="颜色" width="80" />
          <el-table-column prop="status" label="状态" width="80" />
          <el-table-column label="车龄" width="80">
            <template #default="{ row }">{{ calculateVehicleAge(row.reg_date) }}</template>
          </el-table-column>
          <el-table-column prop="vin" label="VIN" width="170" />
          <el-table-column prop="engine_no" label="发动机号" width="120" />
          <el-table-column prop="vehicle_type" label="车辆类型" width="120" />
          <el-table-column prop="energy_type" label="油电类型" width="100" />
          <el-table-column prop="operation_type" label="营运类型" width="100" />
          <el-table-column prop="vehicle_usage" label="车辆用途" width="100" />
          <el-table-column prop="displacement" label="排量" width="80" />
          <el-table-column prop="vehicle_source" label="来源" width="80" />
          <el-table-column prop="address" label="住所地址" min-width="200" show-overflow-tooltip />
          <el-table-column prop="reg_date" label="登记日期" width="110" />
          <el-table-column prop="insurance_expire_date" label="保险到期" width="110" />
          <el-table-column prop="phone2" label="手机号2" width="130" />
        </el-table>
      </div>
      <div v-else class="empty-section"><el-empty description="无车辆信息" :image-size="40" /></div>

      <!-- 家庭成员 -->
      <div class="section" v-if="data.family_members && data.family_members.length">
        <div class="section-title"><span>家庭成员 ({{ data.family_members.length }}人)</span></div>
        <el-table :data="data.family_members" border size="small" class="detail-table">
          <el-table-column prop="relation" label="关系" width="80">
            <template #default="{ row }">
              <span :class="['relation-tag', getRelationClass(row.relation)]">{{ row.relation }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="姓名" width="120">
            <template #default="{ row }">
              <span v-if="!row.name || row.name === '未知'" class="unknown-name">(未录入)</span>
              <span v-else>{{ row.name }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="id_card" label="身份证号" width="180" />
          <el-table-column prop="gender" label="性别" width="60" />
        </el-table>
      </div>

    </div>
    <div v-else class="empty-section"><el-empty description="无人员数据" :image-size="60" /></div>
  </el-dialog>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  visible: Boolean,
  personData: Object,
})
const emit = defineEmits(['update:visible'])

const data = computed(() => props.personData || {})

const calculateVehicleAge = (regDate) => {
  if (!regDate) return '-'
  const reg = new Date(regDate)
  const now = new Date()
  const years = Math.floor((now - reg) / (365 * 24 * 60 * 60 * 1000))
  return years > 0 ? `${years}年` : '<1年'
}

const getRelationClass = (relation) => {
  if (!relation) return ''
  if (relation.includes('女')) return 'relation-female'
  if (relation.includes('子')) return 'relation-son'
  if (relation.includes('配偶')) return 'relation-spouse'
  return ''
}
</script>

<style scoped>
.detail-content {
  padding: 10px;
  max-height: 78vh;
  overflow-y: auto;
}

.detail-content::-webkit-scrollbar {
  width: 8px;
}

.detail-content::-webkit-scrollbar-track {
  background: #0f1f3d;
  border-radius: 4px;
}

.detail-content::-webkit-scrollbar-thumb {
  background: #1e3a5f;
  border-radius: 4px;
}

.detail-content::-webkit-scrollbar-thumb:hover {
  background: #263e60;
}

.section {
  margin-bottom: 16px;
  border: 1px solid #1e3a5f;
  border-radius: 8px;
  padding: 16px;
  background: #0f1f3d;
}

.section-title {
  margin-bottom: 12px;
}

.section-title span {
  color: #00d4ff;
  font-weight: 600;
  font-size: 16px;
}

.empty-section {
  padding: 20px 0;
}

/* descriptions 样式 */
.section :deep(.el-descriptions__label) {
  background: #16243d !important;
  color: #6484a4 !important;
  min-width: 100px;
}

.section :deep(.el-descriptions__content) {
  background: #0f1f3d !important;
  color: #e2e8f0 !important;
}

/* 表格样式 */
.detail-table {
  background: #0f1f3d;
}

.detail-table :deep(.el-table__header th) {
  background: #16243d !important;
  color: #00d4ff;
  font-weight: 600;
  font-size: 13px;
}

.detail-table :deep(.el-table__body td) {
  background: #0f1f3d !important;
  color: #e2e8f0;
}

.detail-table :deep(.el-table__body tr:hover > td) {
  background: #1e3a5f !important;
}

.detail-table :deep(.el-table--border) {
  border-color: #1e3a5f;
}

.detail-table :deep(.el-table__inner-wrapper::before) {
  background-color: #1e3a5f;
}

/* 关系标签颜色 */
.relation-tag {
  font-weight: 500;
}

.relation-female {
  color: #ec4899;
}

.relation-son {
  color: #3b82f6;
}

.relation-spouse {
  color: #f59e0b;
}

.unknown-name {
  color: #6484a4;
}

/* 弹窗样式 */
.person-detail-dialog :deep(.el-dialog) {
  background: #0b1425;
  border: 1px solid #1e3a5f;
}

.person-detail-dialog :deep(.el-dialog__header) {
  background: #0b1425;
  border-bottom: 1px solid #1e3a5f;
  padding: 16px 20px;
  margin-right: 0;
}

.person-detail-dialog :deep(.el-dialog__title) {
  color: #00d4ff;
  font-size: 18px;
  font-weight: 600;
}

.person-detail-dialog :deep(.el-dialog__headerbtn) {
  top: 16px;
  right: 16px;
}

.person-detail-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  color: #6484a4;
}

.person-detail-dialog :deep(.el-dialog__headerbtn .el-dialog__close:hover) {
  color: #00d4ff;
}

.person-detail-dialog :deep(.el-dialog__body) {
  padding: 16px;
  background: #0b1425;
  min-height: 200px;
}
</style>
