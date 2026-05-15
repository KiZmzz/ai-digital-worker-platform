<script setup lang="ts">
import { Cpu, Plus, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import type { AgentRun, Project, Requirement } from '../api/types'

const router = useRouter()
const projects = ref<Project[]>([])
const requirements = ref<Requirement[]>([])
const runs = ref<AgentRun[]>([])
const loading = ref(false)
const form = reactive({
  project_id: '',
  title: '',
  description: '',
  priority: 'medium',
  start_workflow: true
})

async function load() {
  loading.value = true
  try {
    const [projectRes, reqRes, runRes] = await Promise.all([
      api.get<Project[]>('/projects'),
      api.get<Requirement[]>('/requirements'),
      api.get<AgentRun[]>('/runs')
    ])
    projects.value = projectRes.data
    requirements.value = reqRes.data
    runs.value = runRes.data
    if (!form.project_id && projects.value[0]) {
      form.project_id = projects.value[0].id
    }
  } finally {
    loading.value = false
  }
}

async function submitRequirement() {
  const { data } = await api.post<AgentRun | Requirement>('/requirements', form)
  ElMessage.success('需求已提交')
  form.title = ''
  form.description = ''
  if ('requirement_id' in data) {
    router.push(`/runs/${data.id}`)
  } else {
    await load()
  }
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>需求流转</h2>
        <p>提交需求后由调度 Agent 串联产品、开发、SQL、测试、运维和日志分析。</p>
      </div>
      <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
    </div>
    <div class="content-grid">
      <el-card shadow="never">
        <template #header>提交需求</template>
        <el-form label-position="top" @submit.prevent="submitRequirement">
          <el-form-item label="项目">
            <el-select v-model="form.project_id" class="full-width">
              <el-option v-for="project in projects" :key="project.id" :label="project.name" :value="project.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="标题">
            <el-input v-model="form.title" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="form.description" type="textarea" :rows="8" />
          </el-form-item>
          <el-form-item label="优先级">
            <el-segmented
              v-model="form.priority"
              :options="[
                { label: '低', value: 'low' },
                { label: '中', value: 'medium' },
                { label: '高', value: 'high' }
              ]"
            />
          </el-form-item>
          <el-checkbox v-model="form.start_workflow">立即启动 Agent 工作流</el-checkbox>
          <div class="form-actions">
            <el-button type="primary" :icon="Plus" native-type="submit">提交</el-button>
          </div>
        </el-form>
      </el-card>
      <el-card shadow="never">
        <template #header>Agent 运行</template>
        <el-table :data="runs" empty-text="暂无运行">
          <el-table-column prop="status" label="状态" width="120" />
          <el-table-column prop="current_agent" label="Agent" width="160" />
          <el-table-column prop="summary" label="摘要" show-overflow-tooltip />
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button :icon="Cpu" link type="primary" @click="router.push(`/runs/${row.id}`)">追踪</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

