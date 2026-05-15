<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import type { AgentRun, Task } from '../api/types'

const runs = ref<AgentRun[]>([])
const tasks = ref<Task[]>([])
const selectedRun = ref('')

async function loadRuns() {
  runs.value = (await api.get<AgentRun[]>('/runs')).data
  if (!selectedRun.value && runs.value[0]) {
    selectedRun.value = runs.value[0].id
    await loadTasks()
  }
}

async function loadTasks() {
  if (!selectedRun.value) return
  tasks.value = (await api.get<Task[]>(`/runs/${selectedRun.value}/tasks`)).data
}

onMounted(loadRuns)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>任务看板</h2>
        <p>按 Agent 角色查看任务拆解与流转状态。</p>
      </div>
      <el-select v-model="selectedRun" class="run-select" @change="loadTasks">
        <el-option v-for="run in runs" :key="run.id" :label="`${run.status} · ${run.id.slice(0, 8)}`" :value="run.id" />
      </el-select>
    </div>
    <div class="kanban">
      <section v-for="role in ['product_manager', 'developer', 'tester', 'ops']" :key="role" class="kanban-column">
        <h3>{{ role }}</h3>
        <article v-for="task in tasks.filter((item) => item.agent_role === role)" :key="task.id" class="task-card">
          <strong>{{ task.title }}</strong>
          <p>{{ task.description }}</p>
          <el-tag size="small">{{ task.status }}</el-tag>
        </article>
      </section>
    </div>
  </div>
</template>

