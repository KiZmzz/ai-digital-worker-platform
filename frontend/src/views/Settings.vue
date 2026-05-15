<script setup lang="ts">
import { Refresh } from '@element-plus/icons-vue'
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import type { PlatformConfig } from '../api/types'

const config = ref<PlatformConfig | null>(null)

async function load() {
  config.value = (await api.get<PlatformConfig>('/config')).data
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>系统配置</h2>
        <p>查看当前 AI、沙箱和工作流配置。</p>
      </div>
      <el-button :icon="Refresh" @click="load">刷新</el-button>
    </div>
    <el-card shadow="never">
      <el-descriptions v-if="config" :column="2" border>
        <el-descriptions-item label="应用">{{ config.app_name }}</el-descriptions-item>
        <el-descriptions-item label="环境">{{ config.app_env }}</el-descriptions-item>
        <el-descriptions-item label="AI 模式">{{ config.ai_provider_mode }}</el-descriptions-item>
        <el-descriptions-item label="文本模型">{{ config.openai_model }}</el-descriptions-item>
        <el-descriptions-item label="Embedding">{{ config.openai_embedding_model }}</el-descriptions-item>
        <el-descriptions-item label="内联工作流">{{ config.workflows_inline ? '是' : '否' }}</el-descriptions-item>
        <el-descriptions-item label="沙箱要求 Docker">{{ config.sandbox_require_docker ? '是' : '否' }}</el-descriptions-item>
        <el-descriptions-item label="Docker 状态">
          <el-tag :type="config.docker_available ? 'success' : 'warning'">
            {{ config.docker_available ? '可用' : '不可用' }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

