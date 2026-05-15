<script setup lang="ts">
import {
  Collection,
  DataAnalysis,
  Document,
  Files,
  House,
  List,
  Monitor,
  Setting,
  SwitchButton
} from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <el-container class="shell">
    <el-aside class="shell__aside" width="248px">
      <div class="brand">
        <div class="brand__mark">AI</div>
        <div>
          <strong>数字员工平台</strong>
          <span>Multi-Agent Ops</span>
        </div>
      </div>
      <el-menu router class="nav" default-active="/">
        <el-menu-item index="/">
          <el-icon><House /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/projects">
          <el-icon><Files /></el-icon>
          <span>项目</span>
        </el-menu-item>
        <el-menu-item index="/requirements">
          <el-icon><Document /></el-icon>
          <span>需求流转</span>
        </el-menu-item>
        <el-menu-item index="/tasks">
          <el-icon><List /></el-icon>
          <span>任务看板</span>
        </el-menu-item>
        <el-menu-item index="/knowledge">
          <el-icon><Collection /></el-icon>
          <span>知识库</span>
        </el-menu-item>
        <el-menu-item index="/logs">
          <el-icon><Monitor /></el-icon>
          <span>日志分析</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>系统配置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="shell__header">
        <div class="header-title">
          <el-icon><DataAnalysis /></el-icon>
          <span>企业 AI Agent 协作中心</span>
        </div>
        <div class="header-actions">
          <el-select
            v-model="auth.activeOrganizationId"
            size="small"
            class="org-select"
            @change="auth.switchOrganization"
          >
            <el-option
              v-for="org in auth.organizations"
              :key="org.id"
              :label="org.name"
              :value="org.id"
            />
          </el-select>
          <span class="user-name">{{ auth.user?.full_name }}</span>
          <el-button :icon="SwitchButton" size="small" @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main class="shell__main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

