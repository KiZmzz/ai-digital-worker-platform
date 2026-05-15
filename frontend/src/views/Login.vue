<script setup lang="ts">
import { Lock, User } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const mode = ref<'login' | 'register'>('login')
const loading = ref(false)
const form = reactive({
  fullName: '平台管理员',
  organizationName: 'Acme AI Lab',
  email: 'admin@example.com',
  password: 'ChangeMe123!'
})

async function submit() {
  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.login(form.email, form.password)
    } else {
      await auth.register(form.fullName, form.email, form.password, form.organizationName)
    }
    ElMessage.success('已进入平台')
    router.push('/')
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '认证失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <section class="login-panel">
      <div class="login-copy">
        <h1>AI 数字员工平台</h1>
        <p>把需求、研发、测试、运维和日志分析串成可追踪的多 Agent 工作流。</p>
      </div>
      <el-form label-position="top" @submit.prevent="submit">
        <el-segmented v-model="mode" :options="[{ label: '登录', value: 'login' }, { label: '注册', value: 'register' }]" />
        <el-form-item v-if="mode === 'register'" label="姓名">
          <el-input v-model="form.fullName" :prefix-icon="User" />
        </el-form-item>
        <el-form-item v-if="mode === 'register'" label="组织">
          <el-input v-model="form.organizationName" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" :prefix-icon="Lock" show-password />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" class="full-width">
          {{ mode === 'login' ? '登录' : '创建组织并登录' }}
        </el-button>
      </el-form>
    </section>
  </div>
</template>

