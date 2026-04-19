<template>
  <!-- 检测历史页面 -->
  <div class="history-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>
        <el-icon><Clock /></el-icon>
        检测历史
      </h2>
      <p>查看过往的伪脸检测记录和结果</p>
    </div>
    
    <!-- 历史记录列表 -->
    <el-card shadow="hover" class="history-card">
      <template #header>
        <div class="card-header">
          <span>历史记录</span>
          <el-button type="primary" :icon="Refresh" @click="loadHistory" :loading="loading">
            刷新
          </el-button>
        </div>
      </template>
      
      <!-- 数据表格 -->
      <el-table
        v-loading="loading"
        :data="historyList"
        stripe
        style="width: 100%"
        empty-text="暂无检测记录"
      >
        <!-- 任务ID -->
        <el-table-column prop="taskId" label="任务ID" width="200">
          <template #default="{ row }">
            <el-tooltip :content="row.taskId" placement="top">
              <span class="task-id">{{ row.taskId.slice(0, 16) }}...</span>
            </el-tooltip>
          </template>
        </el-table-column>
        
        <!-- 检测结果 -->
        <el-table-column label="检测结果" width="150">
          <template #default="{ row }">
            <div class="result-cell">
              <el-icon 
                :size="20" 
                :color="row.isFake ? '#f56c6c' : '#67c23a'"
              >
                <CircleCheckFilled v-if="!row.isFake" />
                <WarningFilled v-else />
              </el-icon>
              <span :class="['result-text', row.isFake ? 'fake' : 'real']">
                {{ row.isFake ? '伪脸' : '真实' }}
              </span>
            </div>
          </template>
        </el-table-column>
        
        <!-- 置信度 -->
        <el-table-column label="置信度" width="180">
          <template #default="{ row }">
            <div class="confidence-cell">
              <el-progress 
                :percentage="Math.round(row.confidence * 100)" 
                :color="row.isFake ? '#f56c6c' : '#67c23a'"
                :stroke-width="8"
                style="width: 100px"
              />
              <span class="confidence-value">{{ (row.confidence * 100).toFixed(1) }}%</span>
            </div>
          </template>
        </el-table-column>
        
        <!-- 状态 -->
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" effect="light" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <!-- 检测时间 -->
        <el-table-column prop="detectTime" label="检测时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.detectTime) }}
          </template>
        </el-table-column>
        
        <!-- 处理耗时 -->
        <el-table-column prop="processingTime" label="耗时" width="100">
          <template #default="{ row }">
            {{ row.processingTime }}ms
          </template>
        </el-table-column>
        
        <!-- 操作 -->
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button 
              link 
              type="primary" 
              size="small"
              @click="viewDetail(row)"
            >
              查看详情
            </el-button>
            <el-button 
              link 
              type="danger" 
              size="small"
              @click="deleteRecord(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 详情弹窗 -->
    <el-dialog
      v-model="detailVisible"
      title="检测详情"
      width="600px"
      destroy-on-close
    >
      <DetectResult
        v-if="selectedTask"
        :task="selectedTask"
        :is-detecting="false"
        :progress="100"
      />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
/**
 * 检测历史页面
 * 展示过往的检测记录列表
 * 
 * @author Deepfake Detection Team
 * @version 1.0.0
 */

import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Clock, Refresh, CircleCheckFilled, WarningFilled } from '@element-plus/icons-vue'
import { useDetectStore } from '@stores/detect'
import DetectResult from '@components/DetectResult.vue'
import { getDetectHistory } from '@api/detect'
import type { DetectResponse, TaskStatus } from '@types/detect'

// 获取检测store
const detectStore = useDetectStore()

// 本地状态
const loading = ref(false)
const historyList = ref<DetectResponse[]>([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const detailVisible = ref(false)
const selectedTask = ref<DetectResponse | null>(null)

/**
 * 页面加载时获取历史记录
 */
onMounted(() => {
  loadHistory()
})

/**
 * 加载历史记录
 */
async function loadHistory() {
  loading.value = true
  try {
    const response = await getDetectHistory({
      page: currentPage.value - 1,
      size: pageSize.value
    })
    historyList.value = response
    total.value = response.length // 实际项目中应从后端获取总数
    
    // 更新store中的历史记录
    detectStore.setHistory(response)
  } catch (error) {
    console.error('加载历史记录失败:', error)
    ElMessage.error('加载历史记录失败')
  } finally {
    loading.value = false
  }
}

/**
 * 获取状态标签类型
 * 
 * @param status 任务状态
 * @returns Element Plus标签类型
 */
function getStatusType(status: TaskStatus): string {
  const typeMap: Record<TaskStatus, string> = {
    'PENDING': 'info',
    'PROCESSING': 'primary',
    'COMPLETED': 'success',
    'FAILED': 'danger',
    'CANCELLED': 'warning'
  }
  return typeMap[status] || 'info'
}

/**
 * 获取状态文本
 * 
 * @param status 任务状态
 * @returns 状态文本
 */
function getStatusText(status: TaskStatus): string {
  const textMap: Record<TaskStatus, string> = {
    'PENDING': '待处理',
    'PROCESSING': '检测中',
    'COMPLETED': '已完成',
    'FAILED': '失败',
    'CANCELLED': '已取消'
  }
  return textMap[status] || status
}

/**
 * 格式化时间
 * 
 * @param time 时间字符串
 * @returns 格式化后的时间
 */
function formatTime(time?: string): string {
  if (!time) return '-'
  const date = new Date(time)
  return date.toLocaleString('zh-CN')
}

/**
 * 查看详情
 * 
 * @param row 检测记录
 */
function viewDetail(row: DetectResponse) {
  selectedTask.value = row
  detailVisible.value = true
}

/**
 * 删除记录
 * 
 * @param row 检测记录
 */
async function deleteRecord(row: DetectResponse) {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条检测记录吗？',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 从列表中移除
    historyList.value = historyList.value.filter(item => item.taskId !== row.taskId)
    total.value--
    
    ElMessage.success('删除成功')
  } catch {
    // 用户取消删除
  }
}

/**
 * 处理分页大小变化
 * 
 * @param size 新的分页大小
 */
function handleSizeChange(size: number) {
  pageSize.value = size
  loadHistory()
}

/**
 * 处理页码变化
 * 
 * @param page 新的页码
 */
function handleCurrentChange(page: number) {
  currentPage.value = page
  loadHistory()
}
</script>

<style scoped lang="scss">
.history-page {
  min-height: 100vh;
  padding: 100px 5% 60px;
  
  .page-header {
    margin-bottom: 36px;
    
    h2 {
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: clamp(28px, 3vw, 38px);
      font-weight: 800;
      color: #1a1a1a;
      margin-bottom: 12px;
      letter-spacing: -0.5px;
      
      .el-icon {
        color: #667eea;
        background: rgba(102, 126, 234, 0.08);
        padding: 10px;
        border-radius: 12px;
        font-size: 24px;
      }
    }
    
    p {
      color: #666;
      font-size: 16px;
      line-height: 1.6;
    }
  }
  
  .history-card {
    max-width: 1600px;
    border-radius: 20px;
    border: none;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
    
    :deep(.el-card__header) {
      padding: 22px 26px;
      border-bottom: 1px solid rgba(0, 0, 0, 0.05);
      background: linear-gradient(to right, transparent, rgba(102, 126, 234, 0.02));
    }
    
    :deep(.el-card__body) {
      padding: 26px;
    }
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      span {
        font-size: 17px;
        font-weight: 600;
        color: #1a1a1a;
      }
    }
    
    .task-id {
      font-family: 'SF Mono', 'Fira Code', monospace;
      color: #888;
      font-size: 13px;
    }
    
    .result-cell {
      display: flex;
      align-items: center;
      gap: 8px;
      
      .result-text {
        font-weight: 600;
        
        &.real {
          color: #67c23a;
        }
        
        &.fake {
          color: #f56c6c;
        }
      }
    }
    
    .confidence-cell {
      display: flex;
      align-items: center;
      gap: 14px;
      
      .confidence-value {
        font-size: 13px;
        color: #999;
        min-width: 55px;
      }
    }
    
    .pagination-container {
      margin-top: 28px;
      padding-top: 20px;
      display: flex;
      justify-content: flex-end;
      border-top: 1px solid rgba(0, 0, 0, 0.04);
    }
  }
}
</style>
