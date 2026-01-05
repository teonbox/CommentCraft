<template>
  <div class="guide">
    <el-page-header @back="$router.push('/')" title="使用指南" />
    <div class="content">
      <el-card>
        <template #header><h3>如何使用 CommentCraft</h3></template>
        <ol>
          <li>点击"创建新会话"选择评论平台</li>
          <li>上传相关图片（可选，最多20张）</li>
          <li>输入文字描述</li>
          <li>系统自动生成标题和评论</li>
          <li>通过多轮对话优化评论内容</li>
          <li>点击"复制"按钮使用生成的评论</li>
        </ol>
      </el-card>
      
      <el-card>
        <template #header><h3>大众点评评论示例</h3></template>
        <p><strong>描述要点：</strong>菜品口味、环境氛围、服务态度、人均消费</p>
        <p><strong>示例：</strong>这家店真的超级好吃！招牌麻辣香锅味道正宗，环境干净舒适，服务员态度也很好。人均80左右，性价比很高，强烈推荐！</p>
      </el-card>
      
      <el-card>
        <template #header><h3>携程旅游评论示例</h3></template>
        <p><strong>描述要点：</strong>景点特色、交通方式、游玩时长、最佳时间、注意事项</p>
        <p><strong>示例：</strong>这个景点非常值得一去！建议早上8点前到达，可以避开人流。乘地铁2号线到XX站下车步行10分钟即可。建议游玩时间2-3小时，记得带好防晒用品。</p>
      </el-card>
      
      <el-card>
        <template #header><h3>京东淘宝评论示例</h3></template>
        <p><strong>描述要点：</strong>商品质量、物流速度、外观细节、使用感受</p>
        <p><strong>示例：</strong>宝贝收到了，质量不错，和描述的一样。物流很快，包装完好。外观精致，使用起来手感很好。卖家服务态度很好，满意！</p>
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.guide { padding: 20px; min-height: 100vh; background: #f5f5f5; }
.content { max-width: 800px; margin: 20px auto; }
.el-card { margin-bottom: 20px; }
ol { padding-left: 20px; }
li { margin: 10px 0; line-height: 1.6; }
p { margin: 10px 0; line-height: 1.6; }
</style>
