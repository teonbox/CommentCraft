<template>
  <div class="guide-container">
    <el-container>
      <el-header class="guide-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <h2>使用指南</h2>
        <div></div>
      </el-header>
      
      <el-main>
        <div class="guide-content">
          <el-card class="section-card">
            <template #header>
              <h3>快速开始</h3>
            </template>
            <ol>
              <li>点击"创建新Session"选择目标平台</li>
              <li>上传相关图片（可选，最多20张）</li>
              <li>输入详细描述，选择评价类型（正面/负面）</li>
              <li>点击"生成评论"，等待AI生成</li>
              <li>如需优化，继续输入反馈进行多轮调整</li>
              <li>点击"复制"按钮使用生成的评论</li>
            </ol>
          </el-card>
          
          <el-card class="section-card">
            <template #header>
              <h3>平台特点与描述技巧</h3>
            </template>
            
            <div class="platform-guide">
              <h4>📱 大众点评 - 美食</h4>
              <p><strong>风格：</strong>生活化、接地气、有温度</p>
              <p><strong>字数：</strong>100-300字</p>
              <p><strong>描述要点：</strong></p>
              <ul>
                <li>菜品口味、色香味</li>
                <li>环境氛围、装修风格</li>
                <li>服务态度、上菜速度</li>
                <li>人均消费、性价比</li>
                <li>就餐场景、推荐时机</li>
              </ul>
              <p><strong>示例：</strong>"今天和朋友来这家餐厅吃烤鸭，点了招牌烤鸭套餐。鸭皮酥脆，肉质鲜嫩多汁，配上葱丝和甜面酱，口感层次丰富。环境也很不错，装修典雅，服务员态度热情。人均150左右，性价比挺高的。推荐和家人朋友聚餐时来！"</p>
            </div>
            
            <el-divider />
            
            <div class="platform-guide">
              <h4>🏨 大众点评 - 酒店民宿</h4>
              <p><strong>风格：</strong>生活化、注重体验</p>
              <p><strong>字数：</strong>100-300字</p>
              <p><strong>描述要点：</strong></p>
              <ul>
                <li>房间设施、卫生状况</li>
                <li>位置交通、周边环境</li>
                <li>服务质量、入住体验</li>
                <li>特色亮点、性价比</li>
              </ul>
              <p><strong>示例：</strong>"这次出差住了这家酒店，整体感觉不错。房间宽敞明亮，床品很舒适，卫生间干净整洁。地理位置优越，离地铁站很近，出行方便。前台服务热情周到，有问题都能及时解决。早餐品种丰富，味道也不错。价格适中，性价比很高，下次还会选择这里！"</p>
            </div>
            
            <el-divider />
            
            <div class="platform-guide">
              <h4>✈️ 携程旅游</h4>
              <p><strong>风格：</strong>详细描述、攻略性强</p>
              <p><strong>字数：</strong>150-400字</p>
              <p><strong>描述要点：</strong></p>
              <ul>
                <li>景点特色、主要看点</li>
                <li>交通方式、到达路线</li>
                <li>游玩时长、最佳时间</li>
                <li>门票价格、优惠信息</li>
                <li>注意事项、实用建议</li>
              </ul>
              <p><strong>示例：</strong>"上周末去了长城，选择的是八达岭段。建议早上8点前到达，人少景美。从市区坐877路公交直达，车程约1.5小时。爬到好汉坡大概需要2-3小时，体力好的可以继续往上。风景确实壮观，值得一去！建议穿舒适的运动鞋，带足够的水和防晒用品。旺季人多，最好提前网上购票。门票40元，学生半价。秋季去最合适，天气凉爽，风景也美。"</p>
            </div>
            
            <el-divider />
            
            <div class="platform-guide">
              <h4>🛒 京东/淘宝</h4>
              <p><strong>风格：</strong>客观评价、细节描述</p>
              <p><strong>字数：</strong>50-200字</p>
              <p><strong>描述要点：</strong></p>
              <ul>
                <li>商品质量、外观细节</li>
                <li>使用感受、实际效果</li>
                <li>物流速度、包装情况</li>
                <li>卖家服务、售后态度</li>
                <li>性价比、购买建议</li>
              </ul>
              <p><strong>示例：</strong>"收到货了，包装很严实，没有破损。产品质量不错，做工精细，和描述一致。试用了一下，效果符合预期，使用起来很方便。物流很快，第二天就到了。卖家服务态度好，咨询问题回复及时。总体来说性价比很高，值得购买，推荐给大家！"</p>
            </div>
          </el-card>
          
          <el-card class="section-card">
            <template #header>
              <h3>使用技巧</h3>
            </template>
            <ul>
              <li><strong>详细描述：</strong>提供越详细的信息，生成的评论越贴合实际</li>
              <li><strong>图片辅助：</strong>上传相关图片可以让AI更好地理解场景</li>
              <li><strong>多轮优化：</strong>首次生成后可以继续提供反馈进行优化</li>
              <li><strong>保持真实：</strong>描述真实体验，让评论更有说服力</li>
              <li><strong>注意平台：</strong>不同平台有不同风格，创建时请选对平台</li>
            </ul>
          </el-card>
          
          <el-card class="section-card">
            <template #header>
              <h3>常见问题</h3>
            </template>
            <div class="faq">
              <div class="faq-item">
                <p class="question">Q: 为什么生成的评论不够理想？</p>
                <p class="answer">A: 建议提供更详细的描述信息，或者通过多轮对话优化。可以具体说明需要调整的方向。</p>
              </div>
              
              <div class="faq-item">
                <p class="question">Q: 可以上传多少张图片？</p>
                <p class="answer">A: 每个Session最多支持20张图片，单张图片不超过5MB。</p>
              </div>
              
              <div class="faq-item">
                <p class="question">Q: Session会保存多久？</p>
                <p class="answer">A: Session会保存7天，超过7天未更新的Session会被自动清理。</p>
              </div>
              
              <div class="faq-item">
                <p class="question">Q: 可以修改已创建Session的平台吗？</p>
                <p class="answer">A: 不可以。每个Session创建时选择平台后就无法更改，如需更换平台请创建新的Session。</p>
              </div>
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()

const goBack = () => {
  router.push('/')
}
</script>

<style scoped>
.guide-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.guide-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,.08);
  padding: 0 20px;
}

.guide-header h2 {
  margin: 0;
  color: #303133;
}

.guide-content {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.section-card {
  margin-bottom: 20px;
}

.section-card h3 {
  margin: 0;
  color: #303133;
}

.section-card ol,
.section-card ul {
  padding-left: 20px;
}

.section-card li {
  margin: 10px 0;
  line-height: 1.6;
}

.platform-guide {
  margin: 15px 0;
}

.platform-guide h4 {
  color: #409eff;
  margin-bottom: 10px;
}

.platform-guide p {
  margin: 8px 0;
  line-height: 1.6;
}

.platform-guide ul {
  margin: 8px 0;
  padding-left: 20px;
}

.platform-guide ul li {
  margin: 5px 0;
}

.faq {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.faq-item {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.question {
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
}

.answer {
  color: #606266;
  line-height: 1.6;
}
</style>
