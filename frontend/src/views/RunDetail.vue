<script setup lang="ts">
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api/client'
import { openRunSocket } from '../api/ws'
import type { RunDetail } from '../api/types'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const auth = useAuthStore()
const detail = ref<RunDetail | null>(null)
const loading = ref(false)
const events = ref<unknown[]>([])
let socket: WebSocket | null = null

const runId = computed(() => String(route.params.id))
const totalTokens = computed(() =>
  detail.value?.token_usage.reduce((total, item) => total + item.total_tokens, 0) || 0
)

async function load() {
  loading.value = true
  try {
    detail.value = (await api.get<RunDetail>(`/runs/${runId.value}`)).data
  } finally {
    loading.value = false
  }
}

async function retry() {
  await api.post(`/runs/${runId.value}/retry`)
  ElMessage.success('已重新触发运行')
  await load()
}

onMounted(() => {
  load()
  if (auth.token) {
    socket = openRunSocket(runId.value, auth.token, (event) => events.value.unshift(event))
  }
})

onBeforeUnmount(() => {
  socket?.close()
})
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>运行追踪</h2>
        <p>{{ detail?.requirement.title || 'Agent workflow' }}</p>
      </div>
      <div class="inline-actions">
        <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
        <el-button type="primary" @click="retry">重试</el-button>
      </div>
    </div>

    <div v-if="detail" class="run-grid">
      <el-card shadow="never">
        <template #header>状态</template>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="运行 ID">{{ detail.run.id }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag>{{ detail.run.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前 Agent">{{ detail.run.current_agent || '无' }}</el-descriptions-item>
          <el-descriptions-item label="Token">{{ totalTokens }}</el-descriptions-item>
          <el-descriptions-item label="摘要">{{ detail.run.summary || '等待输出' }}</el-descriptions-item>
        </el-descriptions>
      </el-card>

      <el-card shadow="never">
        <template #header>任务</template>
        <el-timeline>
          <el-timeline-item
            v-for="task in detail.tasks"
            :key="task.id"
            :timestamp="task.agent_role"
            placement="top"
          >
            <strong>{{ task.title }}</strong>
            <p>{{ task.description }}</p>
            <el-tag size="small">{{ task.status }}</el-tag>
          </el-timeline-item>
        </el-timeline>
      </el-card>

      <el-card shadow="never">
        <template #header>Agent 消息</template>
        <div class="message-list">
          <article v-for="message in detail.messages" :key="message.id" class="message-item">
            <span>{{ message.agent_role }}</span>
            <p>{{ message.content }}</p>
          </article>
        </div>
      </el-card>

      <el-card shadow="never">
        <template #header>产物</template>
        <el-tabs>
          <el-tab-pane
            v-for="artifact in detail.artifacts"
            :key="artifact.id"
            :label="`${artifact.kind}: ${artifact.name}`"
          >
            <pre class="code-block">{{ artifact.content }}</pre>
          </el-tab-pane>
        </el-tabs>
      </el-card>

      <el-card shadow="never">
        <template #header>工具调用</template>
        <el-table :data="detail.tool_calls" empty-text="暂无工具调用">
          <el-table-column prop="tool_name" label="工具" width="180" />
          <el-table-column prop="status" label="状态" width="160" />
          <el-table-column label="输出">
            <template #default="{ row }">
              <pre class="table-json">{{ JSON.stringify(row.output_json, null, 2) }}</pre>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <el-card shadow="never">
        <template #header>WebSocket 事件</template>
        <pre class="code-block">{{ JSON.stringify(events, null, 2) }}</pre>
      </el-card>
    </div>
  </div>
</template>

