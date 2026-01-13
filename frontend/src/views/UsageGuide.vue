<template>
  <div class="usage-guide">
    <el-container>
      <el-header class="header">
        <el-button :icon="ArrowLeft" @click="goBack">Back to Sessions</el-button>
        <h1>Usage Guide</h1>
      </el-header>
      
      <el-main>
        <el-card v-if="loading">
          <el-skeleton :rows="10" animated />
        </el-card>
        
        <div v-else-if="guide" class="guide-content">
          <el-card class="intro-card">
            <h2>{{ guide.title }}</h2>
            <p class="intro">{{ guide.introduction }}</p>
          </el-card>
          
          <el-card class="workflow-card">
            <h3>How to Use CommentCraft</h3>
            <el-timeline>
              <el-timeline-item
                v-for="(step, index) in guide.workflow"
                :key="index"
                :timestamp="step"
                placement="top"
              >
                {{ step }}
              </el-timeline-item>
            </el-timeline>
          </el-card>
          
          <div class="platforms-section">
            <h3>Platform-Specific Guidelines</h3>
            <el-collapse accordion>
              <el-collapse-item
                v-for="platform in guide.platforms"
                :key="platform.name"
                :title="platform.name"
                :name="platform.name"
              >
                <div class="platform-details">
                  <el-descriptions :column="1" border>
                    <el-descriptions-item label="Description">
                      {{ platform.description }}
                    </el-descriptions-item>
                    <el-descriptions-item label="Focus">
                      {{ platform.focus }}
                    </el-descriptions-item>
                    <el-descriptions-item label="Tone">
                      {{ platform.tone }}
                    </el-descriptions-item>
                    <el-descriptions-item label="Length">
                      {{ platform.length }}
                    </el-descriptions-item>
                  </el-descriptions>
                  
                  <div class="tips-section">
                    <h4>Tips for Better Comments:</h4>
                    <ul>
                      <li v-for="(tip, index) in platform.tips" :key="index">{{ tip }}</li>
                    </ul>
                  </div>
                  
                  <div class="example-section">
                    <h4>Example Comment:</h4>
                    <el-card class="example-card">
                      <p>{{ platform.example }}</p>
                    </el-card>
                  </div>
                </div>
              </el-collapse-item>
            </el-collapse>
          </div>
          
          <el-card class="tips-card">
            <h3>General Tips</h3>
            <ul class="general-tips">
              <li v-for="(tip, index) in guide.tips" :key="index">{{ tip }}</li>
            </ul>
          </el-card>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import api from '@/api'

export default {
  name: 'UsageGuide',
  components: {
    ArrowLeft
  },
  setup() {
    const router = useRouter()
    const loading = ref(false)
    const guide = ref(null)
    
    const loadGuide = async () => {
      loading.value = true
      try {
        const response = await api.getGuide()
        guide.value = response.data
      } catch (error) {
        ElMessage.error('Failed to load guide: ' + (error.response?.data?.detail || error.message))
      } finally {
        loading.value = false
      }
    }
    
    const goBack = () => {
      router.push('/')
    }
    
    onMounted(() => {
      loadGuide()
    })
    
    return {
      loading,
      guide,
      goBack
    }
  }
}
</script>

<style scoped>
.usage-guide {
  min-height: 100vh;
  background: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px;
}

.header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.el-main {
  max-width: 1000px;
  margin: 0 auto;
  padding: 30px 20px;
}

.guide-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.intro-card h2 {
  color: #409eff;
  margin-top: 0;
  margin-bottom: 15px;
}

.intro {
  font-size: 16px;
  color: #606266;
  line-height: 1.6;
}

.workflow-card h3,
.platforms-section h3,
.tips-card h3 {
  color: #303133;
  margin-top: 0;
  margin-bottom: 20px;
}

.platforms-section {
  margin-top: 10px;
}

.platforms-section h3 {
  margin-bottom: 15px;
  font-size: 20px;
}

.platform-details {
  padding: 10px 0;
}

.tips-section {
  margin-top: 20px;
}

.tips-section h4,
.example-section h4 {
  color: #409eff;
  margin-bottom: 10px;
}

.tips-section ul {
  margin: 0;
  padding-left: 20px;
}

.tips-section li {
  margin-bottom: 8px;
  line-height: 1.6;
}

.example-section {
  margin-top: 20px;
}

.example-card {
  background: #f5f7fa;
  border: none;
}

.example-card p {
  margin: 0;
  line-height: 1.8;
  font-size: 15px;
  color: #303133;
}

.general-tips {
  margin: 0;
  padding-left: 20px;
}

.general-tips li {
  margin-bottom: 10px;
  line-height: 1.6;
  font-size: 15px;
}

@media (max-width: 768px) {
  .header h1 {
    font-size: 18px;
  }
  
  .intro-card h2 {
    font-size: 20px;
  }
}
</style>
