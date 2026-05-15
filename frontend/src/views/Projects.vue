<script setup lang="ts">
import { Plus, Refresh } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api/client'
import type { Project } from '../api/types'

const projects = ref<Project[]>([])
const loading = ref(false)
const form = reactive({ name: '', description: '' })

async function load() {
  loading.value = true
  try {
    projects.value = (await api.get<Project[]>('/projects')).data
  } finally {
    loading.value = false
  }
}

async function createProject() {
  await api.post('/projects', form)
  ElMessage.success('项目已创建')
  form.name = ''
  form.description = ''
  await load()
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>项目</h2>
        <p>按项目隔离需求、知识库、运行记录和产物。</p>
      </div>
      <el-button :icon="Refresh" :loading="loading" @click="load">刷新</el-button>
    </div>
    <div class="content-grid">
      <el-card shadow="never">
        <template #header>创建项目</template>
        <el-form label-position="top" @submit.prevent="createProject">
          <el-form-item label="名称">
            <el-input v-model="form.name" />
          </el-form-item>
          <el-form-item label="描述">
            <el-input v-model="form.description" type="textarea" :rows="5" />
          </el-form-item>
          <el-button type="primary" :icon="Plus" native-type="submit">创建</el-button>
        </el-form>
      </el-card>
      <el-card shadow="never">
        <template #header>项目列表</template>
        <el-table :data="projects" empty-text="暂无项目">
          <el-table-column prop="name" label="名称" width="180" />
          <el-table-column prop="description" label="描述" show-overflow-tooltip />
          <el-table-column prop="created_at" label="创建时间" width="220" />
        </el-table>
      </el-card>
    </div>
  </div>
</template>

