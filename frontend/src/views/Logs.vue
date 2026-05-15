<script setup lang="ts">
import { Plus, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api/client'
import type { SystemLog } from '../api/types'

const logs = ref<SystemLog[]>([])
const form = reactive({
  level: 'error',
  source: 'api',
  message: '',
  analyze: true
})

async function load() {
  logs.value = (await api.get<SystemLog[]>('/logs')).data
}

async function createLog() {
  await api.post('/logs', form)
  ElMessage.success('日志已提交分析')
  form.message = ''
  await load()
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>日志分析</h2>
        <p>提交异常日志，由日志 Agent 输出根因假设与处置建议。</p>
      </div>
      <el-button :icon="Refresh" @click="load">刷新</el-button>
    </div>
    <div class="content-grid">
      <el-card shadow="never">
        <template #header>提交日志</template>
        <el-form label-position="top" @submit.prevent="createLog">
          <el-form-item label="等级">
            <el-segmented
              v-model="form.level"
              :options="[
                { label: 'Info', value: 'info' },
                { label: 'Warn', value: 'warning' },
                { label: 'Error', value: 'error' }
              ]"
            />
          </el-form-item>
          <el-form-item label="来源">
            <el-input v-model="form.source" />
          </el-form-item>
          <el-form-item label="日志内容">
            <el-input v-model="form.message" type="textarea" :rows="9" />
          </el-form-item>
          <el-checkbox v-model="form.analyze">使用 AI 分析</el-checkbox>
          <div class="form-actions">
            <el-button type="primary" :icon="Plus" native-type="submit">提交</el-button>
          </div>
        </el-form>
      </el-card>
      <el-card shadow="never">
        <template #header>分析记录</template>
        <el-timeline>
          <el-timeline-item v-for="log in logs" :key="log.id" :timestamp="log.created_at" placement="top">
            <el-tag size="small">{{ log.level }}</el-tag>
            <strong class="timeline-title">{{ log.source }}</strong>
            <p>{{ log.message }}</p>
            <pre class="analysis-block">{{ log.analysis }}</pre>
          </el-timeline-item>
        </el-timeline>
      </el-card>
    </div>
  </div>
</template>

