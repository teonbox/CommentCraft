# CommentCraft
基于人工智能的工具，从图像和描述生成上下文相关的评论

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行服务器
```bash
# 使用 uvicorn 运行
uvicorn main:app --reload

# 或直接运行 Python 文件
python main.py
```

服务器将在 http://localhost:8000 启动

### API 文档
启动服务器后，访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### API 端点

#### GET /
健康检查端点，返回 API 状态信息

#### GET /health
健康检查端点

#### POST /generate-comment
生成上下文相关的评论

请求体示例：
```json
{
  "text": "这是需要评论的文本",
  "context": "可选的上下文信息"
}
```

响应示例：
```json
{
  "comment": "生成的评论内容",
  "status": "success"
}
