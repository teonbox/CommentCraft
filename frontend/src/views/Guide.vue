<template>
  <div class="guide-container">
    <el-container>
      <el-header class="guide-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <h2>使用指南</h2>
      </el-header>
      
      <el-main class="guide-main">
        <el-card class="guide-section">
          <template #header>
            <h3>快速开始</h3>
          </template>
          <el-steps :active="3" direction="vertical">
            <el-step title="选择平台" description="创建新评论时选择目标平台（大众点评、携程旅游、京东淘宝）" />
            <el-step title="输入内容" description="上传相关图片（可选，最多20张）并输入文字描述" />
            <el-step title="生成评论" description="AI将自动生成符合平台风格的评论" />
            <el-step title="优化调整" description="通过对话方式不断优化评论内容" />
          </el-steps>
        </el-card>
        
        <el-card class="guide-section">
          <template #header>
            <h3>平台特点</h3>
          </template>
          
          <el-collapse>
            <el-collapse-item title="大众点评" name="dianping">
              <div class="platform-guide">
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="适用场景">美食、休闲娱乐、生活服务评论</el-descriptions-item>
                  <el-descriptions-item label="语言风格">生活化、接地气、有温度</el-descriptions-item>
                  <el-descriptions-item label="建议字数">100-300字</el-descriptions-item>
                  <el-descriptions-item label="常用元素">菜品推荐、人均消费、环境氛围、服务体验</el-descriptions-item>
                </el-descriptions>
                <div class="example-box">
                  <h4>示例描述</h4>
                  <p>店里的招牌菜红烧肉特别好吃，肥瘦相间，入口即化。环境也很不错，适合家庭聚餐。服务员态度很好，上菜速度也快。人均80元左右，性价比很高。</p>
                </div>
              </div>
            </el-collapse-item>
            
            <el-collapse-item title="携程旅游" name="ctrip">
              <div class="platform-guide">
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="适用场景">景点游览、酒店住宿、旅行体验评论</el-descriptions-item>
                  <el-descriptions-item label="语言风格">详细描述、攻略性强</el-descriptions-item>
                  <el-descriptions-item label="建议字数">150-400字</el-descriptions-item>
                  <el-descriptions-item label="常用元素">交通方式、游玩时长、最佳时间、实用建议</el-descriptions-item>
                </el-descriptions>
                <div class="example-box">
                  <h4>示例描述</h4>
                  <p>长城很壮观，建议早上8点前到达避开人流。从市区坐地铁到昌平再转公交很方便。游览大约需要4-5小时，记得带足够的水和食物。秋天去最好，天气凉爽景色美。</p>
                </div>
              </div>
            </el-collapse-item>
            
            <el-collapse-item title="京东淘宝" name="jd">
              <div class="platform-guide">
                <el-descriptions :column="1" border>
                  <el-descriptions-item label="适用场景">商品购物、产品使用评价</el-descriptions-item>
                  <el-descriptions-item label="语言风格">客观评价、细节描述</el-descriptions-item>
                  <el-descriptions-item label="建议字数">50-200字</el-descriptions-item>
                  <el-descriptions-item label="常用元素">商品质量、物流速度、使用感受、性价比</el-descriptions-item>
                </el-descriptions>
                <div class="example-box">
                  <h4>示例描述</h4>
                  <p>手机收到了，外观很漂亮，屏幕清晰。运行速度快，玩游戏不卡。拍照效果不错，夜景模式很实用。物流很快，包装完好。客服态度很好，有问必答。总体很满意。</p>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>
        </el-card>
        
        <el-card class="guide-section">
          <template #header>
            <h3>使用技巧</h3>
          </template>
          <el-timeline>
            <el-timeline-item timestamp="技巧 1" placement="top">
              <el-card>
                <h4>详细描述</h4>
                <p>提供越详细的信息，生成的评论越具体。包括具体的菜品名称、景点特色、商品型号等。</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="技巧 2" placement="top">
              <el-card>
                <h4>配图说明</h4>
                <p>上传相关图片可以让AI更好地理解场景。图片应清晰、相关性强。</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="技巧 3" placement="top">
              <el-card>
                <h4>多轮优化</h4>
                <p>如果生成的评论不满意，可以继续输入反馈信息进行优化，比如"再详细一些"、"语气更轻松一些"等。</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="技巧 4" placement="top">
              <el-card>
                <h4>真实感受</h4>
                <p>描述真实的体验和感受，避免夸张或虚假内容。</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
        
        <el-card class="guide-section">
          <template #header>
            <h3>注意事项</h3>
          </template>
          <el-alert
            v-for="(tip, index) in tips"
            :key="index"
            :title="tip.title"
            :type="tip.type"
            :description="tip.description"
            show-icon
            :closable="false"
            style="margin-bottom: 10px"
          />
        </el-card>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'

export default {
  name: 'Guide',
  components: {
    ArrowLeft
  },
  setup() {
    const router = useRouter()
    
    const tips = ref([
      {
        title: '图片限制',
        type: 'info',
        description: '每个会话最多上传20张图片，单张图片不超过5MB。支持JPG、PNG、GIF、WebP等格式。'
      },
      {
        title: '会话管理',
        type: 'warning',
        description: '超过7天未更新的会话将被自动清理。重要的评论请及时复制保存。'
      },
      {
        title: '平台锁定',
        type: 'info',
        description: '创建会话时选择的平台不可更改，如需更换平台请创建新会话。'
      },
      {
        title: '生成时间',
        type: 'success',
        description: '标题生成通常在5秒内完成，评论生成通常在10秒内完成。'
      }
    ])
    
    const goBack = () => {
      router.push('/')
    }
    
    return {
      tips,
      goBack,
      ArrowLeft
    }
  }
}
</script>

<style scoped>
.guide-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.guide-header {
  display: flex;
  align-items: center;
  gap: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
}

.guide-header h2 {
  margin: 0;
}

.guide-main {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.guide-section {
  margin-bottom: 20px;
}

.guide-section h3 {
  margin: 0;
}

.platform-guide {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.example-box {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  border-left: 4px solid #667eea;
}

.example-box h4 {
  margin: 0 0 10px 0;
  color: #667eea;
}

.example-box p {
  margin: 0;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .guide-header {
    padding: 10px;
  }
  
  .guide-main {
    padding: 10px;
  }
}
</style>
