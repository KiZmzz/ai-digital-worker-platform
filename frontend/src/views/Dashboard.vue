<script setup lang="ts">
import { Refresh } from '@element-plus/icons-vue'
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import type { AgentRun, PlatformConfig, Project, Requirement } from '../api/types'

const projects = ref<Project[]>([])
const requirements = ref<Requirement[]>([])
const runs = ref<AgentRun[]>([])
const config = ref<PlatformConfig | null>(null)
const usage = ref({ total_tokens: 0, metered_runs: 0 })
const loading = ref(false)

async function load() {
  loading.value = true
  try {
    const [projectRes, requirementRes, runRes, configRes, usageRes] = await Promise.all([
      api.get<Project[]>('/projects'),
      api.get<Requirement[]>('/requirements'),
      api.get<AgentRun[]>('/runs'),
      api.get<PlatformConfig>('/config'),
      api.get('/usage/summary')
    ])
    projects.value = projectRes.data
    requirements.value = requirementRes.data
    runs.value = runRes.data
    config.value = configRes.data
    usage.value = usageRes.data
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>工作台</h2>
        <p>查看多 Agent 平台当前运行态势。</p>
      </div>
      <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
    </div>

    <div class="metrics-grid">
      <el-card shadow="never">
        <span>项目</span>
        <strong>{{ projects.length }}</strong>
      </el-card>
      <el-card shadow="never">
        <span>需求</span>
        <strong>{{ requirements.length }}</strong>
      </el-card>
      <el-card shadow="never">
        <span>运行</span>
        <strong>{{ runs.length }}</strong>
      </el-card>
      <el-card shadow="never">
        <span>Token</span>
        <strong>{{ usage.total_tokens }}</strong>
      </el-card>
    </div>

    <div class="content-grid">
      <el-card shadow="never">
        <template #header>最近运行</template>
        <el-table :data="runs.slice(0, 8)" empty-text="暂无运行">
          <el-table-column prop="status" label="状态" width="120" />
          <el-table-column prop="current_agent" label="当前 Agent" width="150" />
          <el-table-column prop="summary" label="摘要" show-overflow-tooltip />
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-link type="primary" :href="`/runs/${row.id}`">详情</el-link>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card shadow="never">
        <template #header>系统状态</template>
        <el-descriptions v-if="config" :column="1" border>
          <el-descriptions-item label="环境">{{ config.app_env }}</el-descriptions-item>
          <el-descriptions-item label="AI Provider">{{ config.ai_provider_mode }}</el-descriptions-item>
          <el-descriptions-item label="模型">{{ config.openai_model }}</el-descriptions-item>
          <el-descriptions-item label="Docker">
            <el-tag :type="config.docker_available ? 'success' : 'warning'">
              {{ config.docker_available ? '可用' : '不可用' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>
  </div>
</template>

