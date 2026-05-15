<script setup lang="ts">
import { Plus, Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { onMounted, reactive, ref } from 'vue'
import { api } from '../api/client'
import type { KnowledgeDocument, Project } from '../api/types'

interface SearchResult {
  document_id: string
  chunk_id: string
  title: string
  content: string
  score: number
}

const docs = ref<KnowledgeDocument[]>([])
const projects = ref<Project[]>([])
const results = ref<SearchResult[]>([])
const query = ref('')
const form = reactive({ project_id: '', title: '', content: '', source: 'manual' })

async function load() {
  const [docRes, projectRes] = await Promise.all([
    api.get<KnowledgeDocument[]>('/knowledge'),
    api.get<Project[]>('/projects')
  ])
  docs.value = docRes.data
  projects.value = projectRes.data
}

async function createDoc() {
  await api.post('/knowledge', {
    project_id: form.project_id || null,
    title: form.title,
    content: form.content,
    source: form.source
  })
  ElMessage.success('知识已入库')
  form.title = ''
  form.content = ''
  await load()
}

async function search() {
  results.value = (await api.get<SearchResult[]>('/knowledge/search', { params: { q: query.value } })).data
}

onMounted(load)
</script>

<template>
  <div class="page">
    <div class="page__header">
      <div>
        <h2>知识库</h2>
        <p>沉淀项目知识并用于 Agent 检索增强。</p>
      </div>
      <el-input v-model="query" class="search-input" placeholder="搜索知识" @keyup.enter="search">
        <template #append>
          <el-button :icon="Search" @click="search" />
        </template>
      </el-input>
    </div>
    <div class="content-grid">
      <el-card shadow="never">
        <template #header>新增知识</template>
        <el-form label-position="top" @submit.prevent="createDoc">
          <el-form-item label="项目">
            <el-select v-model="form.project_id" clearable class="full-width">
              <el-option v-for="project in projects" :key="project.id" :label="project.name" :value="project.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="标题">
            <el-input v-model="form.title" />
          </el-form-item>
          <el-form-item label="内容">
            <el-input v-model="form.content" type="textarea" :rows="8" />
          </el-form-item>
          <el-button type="primary" :icon="Plus" native-type="submit">入库</el-button>
        </el-form>
      </el-card>
      <el-card shadow="never">
        <template #header>检索结果</template>
        <div v-if="results.length" class="message-list">
          <article v-for="result in results" :key="result.chunk_id" class="message-item">
            <span>{{ result.title }} · {{ result.score.toFixed(3) }}</span>
            <p>{{ result.content }}</p>
          </article>
        </div>
        <el-table v-else :data="docs" empty-text="暂无知识">
          <el-table-column prop="title" label="标题" />
          <el-table-column prop="source" label="来源" width="140" />
          <el-table-column prop="created_at" label="创建时间" width="220" />
        </el-table>
      </el-card>
    </div>
  </div>
</template>

