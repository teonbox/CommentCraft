<template>
  <div class="guide-container">
    <el-header class="header">
      <div class="header-content">
        <el-button type="primary" link @click="$router.back()">
          <el-icon><arrow-left /></el-icon> 返回
        </el-button>
        <h2>使用指南</h2>
      </div>
    </el-header>

    <div class="guide-content">
      <el-card class="guide-section">
        <h3>快速开始</h3>
        <ol>
          <li>点击"新建会话"创建一个新的评论生成会话</li>
          <li>选择目标平台（大众点评/携程旅游/京东淘宝）</li>
          <li>输入描述文字，可选择上传图片（最多20张）</li>
          <li>点击"生成标题"自动生成会话标题</li>
          <li>点击"生成评论"获取AI生成的评论</li>
          <li>根据需要输入反馈进行多轮优化</li>
          <li>点击复制按钮将评论复制到剪贴板</li>
        </ol>
      </el-card>

      <el-card class="guide-section">
        <h3>大众点评评论技巧</h3>
        <p>适合美食、餐厅评论</p>
        <ul>
          <li>强调美食口味、环境氛围、服务体验</li>
          <li>使用生活化、接地气的语言</li>
          <li>可以提及菜品推荐、人均消费、就餐场景</li>
          <li>建议字数：100-300字</li>
        </ul>
        <el-divider />
        <p><strong>示例描述：</strong></p>
        <p>今天和朋友来这家川菜馆聚餐，点了麻婆豆腐、水煮鱼和宫保鸡丁。麻婆豆腐麻辣鲜香，豆腐嫩滑入味。水煮鱼分量足，鱼肉新鲜。环境干净整洁，服务员态度很好。人均80元左右，性价比不错。</p>
      </el-card>

      <el-card class="guide-section">
        <h3>携程旅游评论技巧</h3>
        <p>适合景点、旅游体验分享</p>
        <ul>
          <li>突出景点特色和旅行体验</li>
          <li>提供实用信息（交通、游玩时长、最佳时间）</li>
          <li>包含注意事项和旅游建议</li>
          <li>建议字数：150-400字</li>
        </ul>
        <el-divider />
        <p><strong>示例描述：</strong></p>
        <p>周末去了黄山，风景确实很美。早上6点从山脚开始爬，大概3小时到山顶。云海和日出都看到了，非常震撼。建议穿舒适的运动鞋，带足够的水和干粮。山上气温比山下低10度左右，记得带外套。</p>
      </el-card>

      <el-card class="guide-section">
        <h3>京东淘宝评论技巧</h3>
        <p>适合商品购买评价</p>
        <ul>
          <li>关注商品质量、物流速度、性价比</li>
          <li>描述商品外观和使用感受</li>
          <li>评价卖家服务</li>
          <li>建议字数：50-200字</li>
        </ul>
        <el-divider />
        <p><strong>示例描述：</strong></p>
        <p>买的这款手机壳，质量不错，手感很好。颜色和图片一样，没有色差。包装完整，物流很快，第二天就到了。价格也合理，比实体店便宜。客服态度好，推荐购买。</p>
      </el-card>

      <el-card class="guide-section">
        <h3>注意事项</h3>
        <ul>
          <li>图片格式支持：JPG、PNG、GIF、WebP</li>
          <li>单张图片大小不超过5MB</li>
          <li>每个会话最多上传20张图片</li>
          <li>会话在7天未活动后会被自动清理</li>
          <li>可以随时手动删除不需要的会话</li>
        </ul>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ArrowLeft } from '@element-plus/icons-vue'
</script>

<style scoped>
.guide-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 0 20px;
  height: 60px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 15px;
  height: 100%;
}

.header-content h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.guide-content {
  max-width: 800px;
  margin: 0 auto;
  padding: 30px 20px;
}

.guide-section {
  margin-bottom: 20px;
}

.guide-section h3 {
  color: #303133;
  margin-bottom: 15px;
}

.guide-section p {
  color: #606266;
  line-height: 1.8;
  margin: 10px 0;
}

.guide-section ul,
.guide-section ol {
  color: #606266;
  line-height: 2;
  padding-left: 20px;
}

.guide-section li {
  margin: 8px 0;
}

@media (max-width: 768px) {
  .guide-content {
    padding: 20px 15px;
  }
}
</style>
