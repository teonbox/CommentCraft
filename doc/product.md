# 智能评论生成器 - 产品需求文档 / Intelligent Comment Generator - Product Requirements Document

## 1. 产品概述 / Product Overview

智能评论生成器是一个基于 AI 的工具，帮助用户快速生成符合不同平台风格的评论内容。用户可以上传图片、提供文字描述，系统将根据目标平台的特点和模板规则，自动生成高质量的评论文本。

The Intelligent Comment Generator is an AI-based tool that helps users quickly generate comment content that conforms to different platform styles. Users can upload images and provide text descriptions, and the system will automatically generate high-quality comment text based on the characteristics and template rules of the target platform.

## 2. 核心功能需求 / Core Functional Requirements

### 2.1 用户认证与管理 / User Authentication and Management

#### 2.1.1 用户登录 / User Login
- 默认访问显示登录页面
- 通过用户名和密码进行登录
- 支持"记住登录状态"功能
- 登录后可以注销退出

**English:**
- Default access displays login page
- Login with username and password
- Support "Remember login status" feature
- Can log out after login

#### 2.1.2 用户角色 / User Roles
- **普通用户**：可以创建和管理自己的 Session
- **管理员用户**：除普通用户权限外，还可以管理用户和提示词

**English:**
- **Regular User**: Can create and manage their own Sessions
- **Administrator User**: In addition to regular user permissions, can also manage users and prompts

#### 2.1.3 内置用户 / Built-in Users
- 普通用户：`test` / `test`
- 管理员用户：`admin` / `admin`

**English:**
- Regular user: `test` / `test`
- Administrator user: `admin` / `admin`

#### 2.1.4 用户管理（仅管理员）/ User Management (Admin Only)
- 管理员可以管理所有用户
- 用户管理功能包括：创建、删除、修改密码、修改角色等
- 普通用户可以修改自己的密码（需要验证旧密码）
- 管理员不能查看或管理其他用户的 Session

**English:**
- Administrators can manage all users
- User management functions include: create, delete, modify password, modify role, etc.
- Regular users can modify their own password (requires verification of old password)
- Administrators cannot view or manage other users' Sessions

#### 2.1.5 登录状态管理 / Login State Management
- "记住我"功能有效期为 1 周
- 登录页面提供"记住我"复选框
- 支持多设备同时登录
- 记录用户登录日志（登录时间、IP 地址等），日志自动按大小 rotate

**English:**
- "Remember me" function is valid for 1 week
- Login page provides "Remember me" checkbox
- Support simultaneous login on multiple devices
- Record user login logs (login time, IP address, etc.), logs automatically rotate by size

#### 2.1.6 Session 隔离 / Session Isolation
- 每个用户拥有独立的 Session 列表
- 不同用户之间的 Session 完全隔离，互不可见

**English:**
- Each user has an independent Session list
- Sessions between different users are completely isolated and invisible to each other

#### 2.1.7 Session 清理 / Session Cleanup
- 用户可以手动触发清理自己的过期 Session
- 清理功能在用户界面提供"清理过期 Session"按钮

**English:**
- Users can manually trigger cleanup of their own expired Sessions
- Cleanup function provides "Clean expired Sessions" button in user interface

### 2.2 用户访问 / User Access
- 支持移动端（手机）和桌面端（浏览器）访问
- 响应式设计，自适应不同屏幕尺寸

**English:**
- Support mobile (phone) and desktop (browser) access
- Responsive design, adaptive to different screen sizes

### 2.3 Session 管理 / Session Management
- **创建 Session**：用户可以创建多个独立的评论生成会话
- **Session 列表**：
  - 显示所有 Session，按最后修改时间倒序排列
  - 每个 Session 显示自动生成的标题和最后修改时间
  - 支持手动关闭/删除 Session
- **Session 隔离**：每个 Session 独立维护对话历史和生成的评论
- **Session 持久化**：Session 数据保存在数据库中
- **Session 自动清理**：超过配置时间（默认 7 天）未修改的 Session 将被自动删除
- **平台锁定**：每个 Session 创建时选择平台后不可切换
- **标题生成机制**：
  - 基于首次输入的描述和图片，通过 AI 模型自动生成标题
  - 标题生成优先于评论生成
  - 如果标题生成失败，使用默认标题（如"新评论 - [平台名称] - [时间]"）
  - 每轮交互检查标题是否已生成，未生成则重试一次
  - 提供"重新生成标题"按钮，允许用户随时更新标题

**English:**
- **Create Session**: Users can create multiple independent comment generation sessions
- **Session List**:
  - Display all Sessions, sorted by last modified time in descending order
  - Each Session displays automatically generated title and last modified time
  - Support manual close/delete Session
- **Session Isolation**: Each Session independently maintains conversation history and generated comments
- **Session Persistence**: Session data is saved in the database
- **Session Auto-cleanup**: Sessions not modified for longer than the configured time (default 7 days) will be automatically deleted
- **Platform Locking**: Once a platform is selected during Session creation, it cannot be switched
- **Title Generation Mechanism**:
  - Automatically generate title through AI model based on the first input description and images
  - Title generation takes priority over comment generation
  - If title generation fails, use default title (e.g., "New Comment - [Platform Name] - [Time]")
  - Check if title is generated in each interaction round, retry once if not generated
  - Provide "Regenerate Title" button, allowing users to update title at any time

### 2.4 评论生成流程 / Comment Generation Process
1. **选择平台**：用户首先选择目标评论平台（大众点评/携程旅游/京东淘宝），选择后不可更改
2. **提供输入**：
   - 文字描述（必填）
   - 图片上传（可选，最多 20 张，单张 < 5MB）
   - 支持常见图片格式（JPG/JPEG/PNG/GIF/WebP 等）
   - 图片上传失败时自动重试，允许部分图片上传成功
3. **生成标题**：系统首先调用 AI 生成 Session 标题
4. **生成评论**：系统调用 AI 模型生成初始评论
5. **多轮优化**：
   - 用户通过纯文本方式提供反馈（不支持追加图片）
   - 系统根据反馈重新生成修正后的评论
   - 支持无限轮迭代
   - 对话展示类似聊天软件，用户和 AI 交替响应
6. **错误处理**：
   - 生成失败时在 Session 中显示错误信息
   - 提供"重试"按钮允许用户重新生成

**English:**
1. **Select Platform**: Users first select the target comment platform (Dianping/Ctrip Travel/JD Taobao), cannot be changed after selection
2. **Provide Input**:
   - Text description (required)
   - Image upload (optional, up to 20 images, each < 5MB)
   - Support common image formats (JPG/JPEG/PNG/GIF/WebP, etc.)
   - Automatically retry on image upload failure, allow partial image upload success
3. **Generate Title**: System first calls AI to generate Session title
4. **Generate Comment**: System calls AI model to generate initial comment
5. **Multi-round Optimization**:
   - Users provide feedback in plain text (appending images not supported)
   - System regenerates corrected comment based on feedback
   - Support unlimited iteration rounds
   - Conversation display similar to chat software, user and AI alternate responses
6. **Error Handling**:
   - Display error message in Session when generation fails
   - Provide "Retry" button to allow users to regenerate

### 2.5 评论操作 / Comment Operations
- **快速复制**：每条生成的评论旁边提供一键复制按钮
- **历史记录**：在 Session 中保留所有生成的评论版本
- **对比查看**：可以查看不同版本的评论内容
- **使用指南**：提供静态页面展示评论模板示例和描述技巧

**English:**
- **Quick Copy**: Provide one-click copy button next to each generated comment
- **History**: Retain all generated comment versions in Session
- **Compare View**: Can view different versions of comment content
- **Usage Guide**: Provide static page displaying comment template examples and description tips

### 2.6 平台提示词管理（仅管理员）/ Platform Prompt Management (Admin Only)
- 管理员可以查看和编辑不同平台的提示词模板
- 支持的平台：大众点评、携程旅游、京东淘宝
- 提示词修改后立即生效，无需重启服务
- 提示词存储在数据库中
- 支持提示词版本历史记录，记录修改人和修改时间
- 支持回滚到历史版本
- 提示词中使用 `{images}` 占位符表示图片，系统自动替换
- 如果没有图片，`{images}` 占位符替换为"无图片"标记

**English:**
- Administrators can view and edit prompt templates for different platforms
- Supported platforms: Dianping, Ctrip Travel, JD Taobao
- Prompts take effect immediately after modification, no need to restart service
- Prompts are stored in database
- Support prompt version history, recording modifier and modification time
- Support rollback to historical versions
- Use `{images}` placeholder in prompts to represent images, automatically replaced by system
- If no images, `{images}` placeholder is replaced with "no image" marker

### 2.7 平台模板规则 / Platform Template Rules

#### 大众点评 / Dianping
- 强调美食口味、环境氛围、服务体验
- 语言风格：生活化、接地气、有温度
- 建议字数：100-300 字
- 常用元素：菜品推荐、人均消费、就餐场景

**English:**
- Emphasize food taste, environment atmosphere, service experience
- Language style: down-to-earth, warm, relatable
- Recommended word count: 100-300 characters
- Common elements: dish recommendations, average cost, dining scenarios

#### 携程旅游 / Ctrip Travel
- 突出景点特色、旅行体验、实用信息
- 语言风格：详细描述、攻略性强
- 建议字数：150-400 字
- 常用元素：交通方式、游玩时长、最佳时间、注意事项

**English:**
- Highlight scenic spot features, travel experience, practical information
- Language style: detailed description, strong guide orientation
- Recommended word count: 150-400 characters
- Common elements: transportation, duration, best time, precautions

#### 京东淘宝 / JD Taobao
- 关注商品质量、物流速度、性价比
- 语言风格：客观评价、细节描述
- 建议字数：50-200 字
- 常用元素：商品外观、使用感受、卖家服务、物流评价

**English:**
- Focus on product quality, logistics speed, cost-effectiveness
- Language style: objective evaluation, detailed description
- Recommended word count: 50-200 characters
- Common elements: product appearance, user experience, seller service, logistics evaluation

## 3. 技术需求 / Technical Requirements

### 3.1 技术栈要求 / Technology Stack Requirements
- **后端 / Backend**：Python + FastAPI
- **前端 / Frontend**：Vue.js + Element Plus + Vuex
- **数据库 / Database**：SQLite
- **AI 模型 / AI Model**：AWS Bedrock Claude 4.5 Sonnet（Cross Region Inference）
- **配置文件 / Configuration File**：YAML 格式 / YAML format
- **前端路由 / Frontend Routing**：Hash 模式 / Hash mode
- **界面语言 / UI Language**：中文 / Chinese

### 3.2 功能性技术需求 / Functional Technical Requirements
- **用户认证 / User Authentication**：支持用户登录、注销、记住登录状态（1周有效期）/ Support user login, logout, remember login status (1 week validity)
- **权限控制 / Permission Control**：区分普通用户和管理员角色，不同角色有不同权限 / Distinguish regular user and administrator roles, different roles have different permissions
- **数据持久化 / Data Persistence**：用户数据、Session 数据、提示词数据需要持久化存储 / User data, Session data, prompt data need persistent storage
- **图片存储 / Image Storage**：支持图片文件上传和存储，图片按 Session 组织 / Support image file upload and storage, images organized by Session
- **定时任务 / Scheduled Tasks**：每 10 分钟自动清理过期 Session（默认 7 天未更新）/ Automatically clean expired Sessions every 10 minutes (default 7 days without update)
- **日志记录 / Logging**：记录 API 调用、错误信息、用户操作，日志使用英文，支持自动 rotate / Record API calls, error messages, user operations, logs in English, support auto-rotate
- **多模态 AI / Multimodal AI**：支持文本和图片同时输入到 AI 模型 / Support simultaneous text and image input to AI model
- **实时响应 / Real-time Response**：AI 生成过程需要提供加载状态提示 / AI generation process needs to provide loading status indication

### 3.3 非功能性技术需求 / Non-functional Technical Requirements
- **性能要求 / Performance Requirements**：
  - 评论生成响应时间 < 10 秒 / Comment generation response time < 10 seconds
  - 标题生成响应时间 < 5 秒 / Title generation response time < 5 seconds
  - 支持至少 10 个并发 Session / Support at least 10 concurrent Sessions
  
- **安全要求 / Security Requirements**：
  - 密码必须哈希存储 / Passwords must be stored hashed
  - API 接口需要身份验证 / API interfaces require authentication
  - 防止常见安全问题（SQL 注入、XSS 等）/ Prevent common security issues (SQL injection, XSS, etc.)
  
- **可用性要求 / Usability Requirements**：
  - 响应式设计，适配手机和电脑 / Responsive design, adaptive to phones and computers
  - 错误提示清晰，区分错误类型 / Clear error prompts, distinguish error types
  - 移动端操作友好 / Mobile-friendly operations
  
- **可维护性要求 / Maintainability Requirements**：
  - 代码结构清晰 / Clear code structure
  - 详细的日志记录 / Detailed logging
  - 易于扩展新平台 / Easy to extend new platforms
  
- **部署要求 / Deployment Requirements**：
  - 支持本地开发调试 / Support local development debugging
  - 支持 AWS EC2/ECS 部署 / Support AWS EC2/ECS deployment
  - 通过 Python 直接启动服务 / Launch service directly through Python

### 3.4 数据要求 / Data Requirements
- **用户数据 / User Data**：用户名、密码、角色、创建时间、登录日志 / Username, password, role, creation time, login logs
- **Session 数据 / Session Data**：标题、平台、创建时间、更新时间、对话历史 / Title, platform, creation time, update time, conversation history
- **提示词数据 / Prompt Data**：平台、类型、内容、版本历史、创建人、创建时间 / Platform, type, content, version history, creator, creation time
- **图片数据 / Image Data**：存储路径、关联 Session / Storage path, associated Session
- **配置数据 / Configuration Data**：清理周期、图片限制、日志配置、AWS 配置等 / Cleanup cycle, image limits, log configuration, AWS configuration, etc.

### 3.5 集成要求 / Integration Requirements
- **AWS Bedrock 集成 / AWS Bedrock Integration**：
  - 使用本机 IAM 角色或环境变量认证 / Use local IAM role or environment variable authentication
  - 支持多模态输入（文本 + 图片）/ Support multimodal input (text + images)
  - 使用 Cross Region Inference / Use Cross Region Inference
  
- **前后端集成 / Frontend-Backend Integration**：
  - 前端构建产物由后端提供静态文件服务 / Frontend build artifacts served as static files by backend
  - 前后端分离开发 / Frontend and backend developed separately
  
- **数据库集成 / Database Integration**：
  - 首次启动自动创建表结构 / Automatically create table structure on first startup
  - 自动创建内置用户和默认提示词 / Automatically create built-in users and default prompts

### 3.6 约束和限制 / Constraints and Limitations
- 图片上传：单张 < 5MB，每个 Session 最多 20 张
- 支持图片格式：JPG/JPEG/PNG/GIF/WebP 等常见格式
- Session 清理周期：默认 7 天，可配置
- 登录状态有效期：1 周（勾选"记住我"时）
- 不限制用户创建的 Session 数量
- 不限制用户存储空间

**English:**
- Image upload: each < 5MB, up to 20 images per Session
- Supported image formats: JPG/JPEG/PNG/GIF/WebP and other common formats
- Session cleanup cycle: default 7 days, configurable
- Login status validity: 1 week (when "Remember me" is checked)
- No limit on number of Sessions users can create
- No limit on user storage space

## 4. 用户体验需求 / User Experience Requirements

### 4.1 界面要求 / Interface Requirements
- **登录页面 / Login Page**：用户名、密码输入，"记住我"复选框，简洁现代设计 / Username, password input, "Remember me" checkbox, clean modern design
- **主页 / Home Page**：顶部导航栏（用户信息、注销、管理入口），Session 列表，创建按钮，使用指南入口 / Top navigation bar (user info, logout, admin entrance), Session list, create button, usage guide entrance
- **Session 页面 / Session Page**：平台显示，对话区域，输入框，图片上传，操作按钮（复制、重试、返回）/ Platform display, conversation area, input box, image upload, action buttons (copy, retry, return)
- **用户管理页面（管理员）/ User Management Page (Admin)**：用户列表，搜索功能，CRUD 操作 / User list, search function, CRUD operations
- **提示词管理页面（管理员）/ Prompt Management Page (Admin)**：平台选择，类型选择，编辑器，版本历史，回滚功能 / Platform selection, type selection, editor, version history, rollback function
- **使用指南页面 / Usage Guide Page**：静态页面，展示评论示例和描述技巧 / Static page, display comment examples and description tips

### 4.2 交互要求 / Interaction Requirements
- **响应式设计 / Responsive Design**：适配手机和电脑，移动端优先 / Adapt to phones and computers, mobile-first
- **图片上传 / Image Upload**：PC 支持拖拽，移动端调用系统相册/相机 / PC supports drag-and-drop, mobile calls system gallery/camera
- **加载状态 / Loading State**：AI 生成时显示加载提示 / Display loading indication during AI generation
- **错误提示 / Error Messages**：清晰的错误信息，区分错误类型 / Clear error messages, distinguish error types
- **操作反馈 / Operation Feedback**：复制成功提示（1秒后消失）/ Copy success indication (disappear after 1 second)
- **权限控制 / Permission Control**：不同角色显示不同菜单和功能 / Different roles display different menus and functions

### 4.3 用户流程 / User Flow
- **登录流程 / Login Flow**：输入凭证 → 可选勾选"记住我" → 登录 → 跳转主页 / Enter credentials → Optional check "Remember me" → Login → Jump to home page
- **评论生成流程 / Comment Generation Flow**：创建 Session → 选择平台 → 输入描述和图片 → 生成标题和评论 → 多轮优化 → 复制使用 / Create Session → Select platform → Enter description and images → Generate title and comment → Multi-round optimization → Copy and use
- **用户管理流程（管理员）/ User Management Flow (Admin)**：进入管理界面 → 搜索/查看用户 → CRUD 操作 / Enter admin interface → Search/view users → CRUD operations
- **提示词管理流程（管理员）/ Prompt Management Flow (Admin)**：进入管理界面 → 选择平台和类型 → 编辑提示词 → 保存 → 查看历史 → 可选回滚 / Enter admin interface → Select platform and type → Edit prompt → Save → View history → Optional rollback

## 5. 非功能需求 / Non-functional Requirements

### 5.1 性能 / Performance
- 评论生成响应时间：< 10 秒 / Comment generation response time: < 10 seconds
- 标题生成响应时间：< 5 秒 / Title generation response time: < 5 seconds
- 支持并发 Session：至少 10 个 / Support concurrent Sessions: at least 10
- 图片上传限制：单张 < 5MB，每个 Session 最多 20 张 / Image upload limit: each < 5MB, up to 20 per Session
- 支持图片格式：JPG/JPEG/PNG/GIF/WebP 等常见格式 / Supported image formats: JPG/JPEG/PNG/GIF/WebP and other common formats

### 5.2 可用性 / Usability
- 界面简洁直观，无需学习成本 / Simple and intuitive interface, no learning curve
- 移动端操作流畅，按钮大小适合触摸 / Smooth mobile operation, button size suitable for touch
- 提供加载状态提示 / Provide loading status indication
- 响应式设计，适配不同屏幕尺寸 / Responsive design, adapt to different screen sizes
- 错误提示清晰，区分错误类型（客户端错误、服务端错误、网络错误、业务逻辑错误）/ Clear error messages, distinguish error types (client errors, server errors, network errors, business logic errors)

### 5.3 安全性 / Security
- 密码使用哈希存储，不存储明文 / Passwords stored hashed, not in plain text
- 登录状态使用 JWT 或 Session 管理 / Login state managed using JWT or Session
- API 接口需要验证用户身份 / API interfaces require user authentication
- 管理员接口需要验证用户角色 / Administrator interfaces require user role verification
- 防止 SQL 注入、XSS 等常见安全问题 / Prevent SQL injection, XSS and other common security issues

### 5.4 可维护性 / Maintainability
- 详细的日志记录（API 调用、错误信息、用户操作）/ Detailed logging (API calls, error messages, user operations)
- 日志使用英文输出，便于调试和监控 / Logs output in English for easier debugging and monitoring
- 代码结构清晰，策略模式便于扩展新平台 / Clear code structure, strategy pattern for easy extension of new platforms

### 5.5 可扩展性 / Scalability
- 易于添加新的评论平台（通过策略模式）/ Easy to add new comment platforms (through strategy pattern)
- Prompt 模板存储在数据库中，管理员可以通过界面修改 / Prompt templates stored in database, administrators can modify through interface
- 支持未来切换或添加其他 AI 模型 / Support future switching or adding other AI models
- 部署方式灵活：支持本地开发调试和云端部署（AWS EC2/ECS）/ Flexible deployment: support local development debugging and cloud deployment (AWS EC2/ECS)
- 定时任务配置灵活，清理天数可配置 / Flexible scheduled task configuration, cleanup days configurable

## 6. 文档和测试要求 / Documentation and Testing Requirements

### 6.1 文档要求 / Documentation Requirements
- **项目文档组织 / Project Documentation Organization**：
  - 所有详细文档放在 `doc/` 目录下 / All detailed documentation in `doc/` directory
  - 文档使用中文撰写 / Documentation written in Chinese
  - 按功能模块拆分成多个文件 / Split into multiple files by functional modules
  
- **README.md**：
  - 作为项目主文档 / Serve as main project documentation
  - 包含项目简介、快速开始、主要特性 / Include project overview, quick start, main features
  - 详细内容通过链接指向 `doc/` 目录下的文档 / Detailed content links to documents in `doc/` directory
  
- **产品文档（`doc/` 目录）/ Product Documentation (`doc/` directory)**：
  - 产品需求文档 / Product requirements document
  - 功能说明文档 / Feature description document
  - 用户使用指南 / User guide
  
- **技术文档（`doc/` 目录）/ Technical Documentation (`doc/` directory)**：
  - 技术架构文档 / Technical architecture document
  - API 接口文档 / API interface document
  - 数据库设计文档 / Database design document
  - 部署文档 / Deployment document
  - 开发指南 / Development guide

### 6.2 测试要求 / Testing Requirements
- **测试用例文档 / Test Case Documentation**：
  - 放在 `doc/testcase/` 目录下 / Placed in `doc/testcase/` directory
  - 按功能模块拆分测试用例文档 / Split test case documents by functional modules
  - 包含详细的测试场景、测试步骤、预期结果 / Include detailed test scenarios, test steps, expected results
  
- **前端测试 / Frontend Testing**：
  - 确保前端项目构建正确 / Ensure frontend project builds correctly
  - 验证所有页面和组件正常渲染 / Verify all pages and components render properly
  - 验证路由配置正确 / Verify routing configuration is correct
  
- **后端测试 / Backend Testing**：
  - 编写详细的单元测试 / Write detailed unit tests
  - 覆盖所有 API 接口 / Cover all API interfaces
  - 覆盖所有业务逻辑 / Cover all business logic
  - 覆盖数据库操作 / Cover database operations
  - 确保通过所有测试用例 / Ensure all test cases pass
  - 测试覆盖率要求达到合理水平 / Test coverage should reach reasonable level

## 7. Questions / 常见问题

**[问] 图片上传数量是否有限制？每个 Session 最多支持多少张图片？**
**[Q] Is there a limit on the number of image uploads? How many images are supported per Session at most?**

**[答] 这个可配置即可，暂定20张。**
**[A] This can be configurable, tentatively set to 20 images.**

---

**[问] Session 的生命周期如何管理？是否需要自动过期机制（如 24 小时后自动清理）？**
**[Q] How to manage the lifecycle of Sessions? Is an automatic expiration mechanism needed (such as automatic cleanup after 24 hours)?**

**[答] 不需要，一直保持即可。**
**[A] Not needed, keep them indefinitely.**

---

**[问] 评论生成失败时（如 API 调用失败、网络问题）的处理策略是什么？是否需要重试机制？**
**[Q] What is the handling strategy when comment generation fails (such as API call failure, network issues)? Is a retry mechanism needed?**

**[答] 在session中显示失败即可，给出错误信息，以及重试按钮。**
**[A] Just display the failure in the session, provide error information, and a retry button.**

---

**[问] 是否需要对生成的评论进行内容审核（如敏感词过滤）？**
**[Q] Is content review needed for generated comments (such as sensitive word filtering)?**

**[答] 不需要。**
**[A] Not needed.**

---

**[问] Session 标题的自动生成规则是什么？基于首次输入的描述还是平台类型？**
**[Q] What are the automatic generation rules for Session titles? Based on the first input description or platform type?**

**[答] 首次输入的描述和图片信息，由Model来总结的，你需要通过一次Prompt来处理这个。当然这个处理可能失败，所以你要有一个默认的标题，如果处理失败了就用默认的。每一轮交互你会判断标题是否产生，没产生会重试一次。你都是先产生标题，后产生评论。你也会有按钮让我重新计算标题，哪怕已经产生过一次标题,也可以重新计算。**
**[A] Based on the first input description and image information, summarized by the Model. You need to handle this through a Prompt. Of course, this processing may fail, so you need a default title to use if processing fails. In each interaction round, you will check if the title has been generated, and retry once if not. You always generate the title first, then the comment. You will also have a button to let me recalculate the title, even if a title has already been generated once.**

---

**[问] 用户在多轮对话中提供反馈时，是否需要限制反馈的轮次（如最多 5 轮）？**
**[Q] When users provide feedback in multi-round conversations, is it necessary to limit the number of feedback rounds (such as a maximum of 5 rounds)?**

**[答] 不需要限制。你不用关心被攻击的问题。**
**[A] No need to limit. You don't need to worry about attack issues.**

---

**[问] 是否需要提供评论模板示例或使用指南，帮助用户更好地描述需求？**
**[Q] Is it necessary to provide comment template examples or usage guides to help users better describe their needs?**

**[答] 可以。**
**[A] Yes.**

---

**[问] 图片格式支持哪些？是否需要对图片进行压缩或格式转换？**
**[Q] What image formats are supported? Is image compression or format conversion needed?**

**[答] 常见的图片，各种都应该支持。当然主要是JPG。**
**[A] Common images, all kinds should be supported. Of course, mainly JPG.**

---

**[问] 是否需要统计功能（如生成评论的数量、使用最多的平台等）？**
**[Q] Are statistics features needed (such as number of comments generated, most used platform, etc.)?**

**[答] 不需要。**
**[A] Not needed.**

---

**[问] 部署环境是什么？本地运行、云服务器还是容器化部署？**
**[Q] What is the deployment environment? Local run, cloud server, or containerized deployment?**

**[答] 最终云上AWS EC2或者ECS部署，通过python直接启动server暴露端口来访问，你在本地也方便调试。**
**[A] Finally deployed on AWS EC2 or ECS in the cloud, accessed by directly starting the server through Python and exposing ports, you can also easily debug locally.**

---

**[问] 是否需要考虑成本控制？如限制单个 Session 的 API 调用次数？**
**[Q] Is cost control needed? Such as limiting the number of API calls per Session?**

**[答] 不用**
**[A] No need.**

---

**[问] 不同平台的评论规则是否需要支持用户自定义或管理员配置？**
**[Q] Do comment rules for different platforms need to support user customization or administrator configuration?**

**[答] 就设计在代码中即可，由开发者控制。如果需要更新，开发者会更新代码，重新部署的。因为这些规则的更新不频繁。**
**[A] Just design it in the code, controlled by developers. If updates are needed, developers will update the code and redeploy. Because updates to these rules are infrequent.**

---

**[问] 用户在 Session 中是否可以切换平台？还是一个 Session 只能对应一个平台？**
**[Q] Can users switch platforms in a Session? Or can a Session only correspond to one platform?**

**[答] 不能切换**
**[A] Cannot switch.**

---

**[问] 对话历史中，用户的反馈和 AI 的响应如何展示？是否需要区分"标题生成"、"评论生成"、"评论优化"等不同类型的消息？**
**[Q] In conversation history, how are user feedback and AI responses displayed? Is it necessary to distinguish different types of messages such as "title generation", "comment generation", "comment optimization"?**

**[答] 不用，就好像聊天软件一样，一人一轮的响应。**
**[A] No need, just like chat software, one person responds per round.**

---

**[问] 图片上传后是否需要预览功能？用户能否删除已上传的图片？**
**[Q] Is a preview function needed after image upload? Can users delete uploaded images?**

**[答] 不用**
**[A] No need.**

---

**[问] 使用指南的内容形式是什么？是静态页面、弹窗提示，还是集成在输入框附近的帮助文本？**
**[Q] What is the content form of the usage guide? Is it a static page, popup prompt, or help text integrated near the input box?**

**[答] 静态页面就行了**
**[A] Static page is fine.**

---

**[问] Session 列表中除了标题和时间，是否需要显示其他信息（如平台图标、评论数量、最后一条评论预览）？**
**[Q] In the Session list, besides title and time, is it necessary to display other information (such as platform icon, number of comments, preview of last comment)?**

**[答] 不用，标题时间足够**
**[A] No need, title and time are enough.**

---

**[问] 是否需要支持导出功能？例如将某个 Session 的所有评论导出为文本文件？**
**[Q] Is export functionality needed? For example, exporting all comments from a Session to a text file?**

**[答] 不用**
**[A] No need.**

---

**[问] 多轮对话中，用户的反馈是纯文本还是也支持追加图片？**
**[Q] In multi-round conversations, is user feedback pure text or does it also support appending images?**

**[答] 纯文本**
**[A] Pure text.**

---

**[问] AWS Bedrock 的认证方式是什么？使用 IAM 角色、访问密钥，还是其他方式？配置如何管理（环境变量、配置文件）？**
**[Q] What is the authentication method for AWS Bedrock? Using IAM role, access key, or other methods? How is configuration managed (environment variables, configuration files)?**

**[答] 默认用本机的role或者env就行了，代码中不需要额外的配置的。**
**[A] Just use the local machine's role or env by default, no additional configuration needed in the code.**

---

**[问] 是否需要日志记录功能？记录 API 调用、错误信息、用户操作等，便于调试和监控？**
**[Q] Is logging functionality needed? Recording API calls, error messages, user operations, etc., for easier debugging and monitoring?**

**[答] 需要的。代码中使用logging来记录日志，需要各种必要的日志信息，尽量详细，用英文输出日志。**
**[A] Yes. Use logging in the code to record logs, need various necessary log information, as detailed as possible, output logs in English.**

---

**[问] 前端框架倾向于使用哪个？Flask + Jinja2（传统模板）还是 FastAPI + 现代前端框架（如 Vue/React）？**
**[Q] Which frontend framework is preferred? Flask + Jinja2 (traditional template) or FastAPI + modern frontend framework (such as Vue/React)?**

**[答] FastAPI + VUE**
**[A] FastAPI + VUE**

---

**[问] Vue 前端的构建产物如何与 FastAPI 集成？是否需要 FastAPI 静态文件服务，还是前后端完全分离部署？**
**[Q] How are Vue frontend build artifacts integrated with FastAPI? Is FastAPI static file service needed, or are frontend and backend completely separately deployed?**

**[答] 前段Vue项目，单独放在一个目录中，构建的静态文件放到某个目录下。通过Python来Serve整个后段和前端资源。**
**[A] The frontend Vue project is placed in a separate directory, and the built static files are placed in a directory. Serve the entire backend and frontend resources through Python.**

**[问] 数据库 Schema 设计：Session 表需要哪些字段？对话历史如何存储（JSON 字段还是独立的 Message 表）？**
**[Q] Database Schema design: What fields are needed in the Session table? How is conversation history stored (JSON field or independent Message table)?**

**[答] 不需要数据库了，就用本地目录吧，设计一个data目录，每个session对应一个数字id，这个id也对应data目录下一个字目录。设计一个json文件，存储该session的信息，每次对话，你更新这个json文件即可。如果json文件不存在或者出错，则视为是一个损坏的session即可。UI上删除session的时候，你会同步删除data目录下对应的目录，包括json文件，上传的资源，等等。**
**[A] No database needed, just use local directory. Design a data directory, each session corresponds to a numeric id, which also corresponds to a subdirectory under the data directory. Design a json file to store the session information, and update this json file with each conversation. If the json file doesn't exist or has an error, treat it as a corrupted session. When deleting a session in the UI, you will synchronously delete the corresponding directory under the data directory, including the json file, uploaded resources, etc.**

---

**[问] 图片存储路径结构如何设计？是否按 Session ID 分目录存储？**
**[Q] How is the image storage path structure designed? Should directories be organized by Session ID?**

**[答] 保存在服务器上，暂时不用考虑磁盘满的问题，磁盘很大的。你设计一个目录专门用于存储上传文件，每一个session应该有一个id，用数字作为id吧，目录也通过数字来标识。**
**[A] Save on the server, don't worry about disk space for now, the disk is large. Design a directory specifically for storing uploaded files, each session should have an id, use numbers as ids, and directories are also identified by numbers.**

---

**[问] API 接口设计：需要哪些核心 API 端点（如创建 Session、发送消息、生成评论、重新生成标题等）？**
**[Q] API interface design: What core API endpoints are needed (such as create Session, send message, generate comment, regenerate title, etc.)?**

**[答] 一个生成标题，一个生成评论，貌似足够了。有需要更多API的话请提出来与我讨论。**
**[A] One for generating titles, one for generating comments, seems sufficient. If more APIs are needed, please propose them for discussion.**

---

**[问] 前端状态管理：是否使用 Vuex/Pinia，还是简单的组件状态即可？**
**[Q] Frontend state management: Should Vuex/Pinia be used, or is simple component state sufficient?**

**[答] Vuex**
**[A] Vuex**

---

**[问] 移动端适配策略：是否使用 UI 组件库（如 Element Plus、Vuetify、Vant）？**
**[Q] Mobile adaptation strategy: Should a UI component library be used (such as Element Plus, Vuetify, Vant)?**

**[答] Element Plus**
**[A] Element Plus**

---

**[问] 图片上传的实现方式：是否支持拖拽上传？是否需要上传进度显示？**
**[Q] Image upload implementation: Should drag-and-drop upload be supported? Is upload progress display needed?**

**[答] PC上应该支持拖拽上传。但是更多使用场景是手机上，你要设计一个最为友好的文件上传方式。**
**[A] PC should support drag-and-drop upload. But more usage scenarios are on mobile phones, you need to design the most user-friendly file upload method.**

---

**[问] 评论复制功能的实现：使用浏览器 Clipboard API 还是第三方库？复制后是否需要提示？**
**[Q] Comment copy function implementation: Use browser Clipboard API or third-party library? Is a prompt needed after copying?**

**[答] 无所谓。复制后给一个提示，1秒后提示消失即可。**
**[A] Doesn't matter. Give a prompt after copying, the prompt disappears after 1 second.**

---

**[问] 错误处理的粒度：是否需要区分不同类型的错误（网络错误、API 限流、模型错误等）并给出不同提示？**
**[Q] Error handling granularity: Is it necessary to distinguish different types of errors (network errors, API throttling, model errors, etc.) and provide different prompts?**

**[答] 实现基本的错误分类，至少区分：客户端错误（4xx）、服务端错误（5xx）、网络错误、业务逻辑错误。**
**[A] Implement basic error classification, at least distinguish: client errors (4xx), server errors (5xx), network errors, business logic errors.**

---

**[问] 项目结构：前后端代码如何组织？是否采用 monorepo 结构（如 backend/ 和 frontend/ 分离）？**
**[Q] Project structure: How is frontend and backend code organized? Should a monorepo structure be adopted (such as separate backend/ and frontend/)?**

**[答] backend/ 和 frontend/ 分离**
**[A] backend/ and frontend/ separated**

---

**[问] 用户管理功能的具体需求：管理员可以对用户进行哪些操作？普通用户是否可以修改自己的密码？是否需要用户注册功能，还是只能由管理员创建用户？**
**[Q] Specific requirements for user management function: What operations can administrators perform on users? Can regular users modify their own passwords? Is user registration functionality needed, or can users only be created by administrators?**

**[答] 常规的维护，主要是CRUD功能，修改密码功能。用户不允许自己注册，只能管理员添加。**
**[A] Regular maintenance, mainly CRUD functions, password modification function. Users are not allowed to register themselves, only administrators can add them.**

---

**[问] 登录状态管理："记住登录状态"的有效期是多久？是否需要"记住我"的勾选框，还是默认记住？是否需要支持多设备同时登录？**
**[Q] Login state management: How long is the validity period for "remember login status"? Is a "remember me" checkbox needed, or is it remembered by default? Should simultaneous login on multiple devices be supported?**

**[答] 1周。需要"记住我"的勾选框。支持多设备同时登录。**
**[A] 1 week. Need a "remember me" checkbox. Support simultaneous login on multiple devices.**

---

**[问] 提示词管理功能：提示词管理是否只有管理员可以访问和修改？**
**[Q] Prompt management function: Can only administrators access and modify prompt management?**

**[答] 是的，只有管理员可以访问和修改。但是所有人都可以使用这些提示词。**
**[A] Yes, only administrators can access and modify. But everyone can use these prompts.**

---

**[问] 提示词中的图片占位符如何表示（如 `{image_1}`, `{image_2}`）？**
**[Q] How are image placeholders represented in prompts (such as `{image_1}`, `{image_2}`)?**

**[答] 可以，但是如何动态的表示呢？毕竟图片数量是不定的呀。**
**[A] Possible, but how to represent dynamically? After all, the number of images is variable.**

---

**[问] 提示词修改后是否立即生效？**
**[Q] Do prompts take effect immediately after modification?**

**[答] 是的，立即生效。**
**[A] Yes, immediately effective.**

---

**[问] 是否需要提示词的版本历史记录？**
**[Q] Is version history for prompts needed?**

**[答] 好主意，需要**
**[A] Good idea, yes.**

---

**[问] Session 自动清理：7 天的计算基准是 Session 创建时间还是最后修改时间？**
**[Q] Session auto-cleanup: Is the 7-day calculation based on Session creation time or last modification time?**

**[答] 以session最后更新时间，也就是最后响应的时间为准，超过设定周期（默认设置为7天）则自动删除，包括数据库记录，data下的图片等。**
**[A] Based on the session's last update time, which is the last response time. If it exceeds the set cycle (default is 7 days), it will be automatically deleted, including database records, images under data, etc.**

---

**[问] 清理时是否需要通知用户？**
**[Q] Is user notification needed during cleanup?**

**[答] 不需要通知用户。**
**[A] No need to notify users.**

---

**[问] 是否需要提供"归档"功能，让用户标记重要的 Session 不被清理？**
**[Q] Is an "archive" function needed to let users mark important Sessions to prevent cleanup?**

**[答] 不需要归档功能。**
**[A] No archive function needed.**

---

**[问] 数据库迁移：是否需要提供从现有文件系统数据迁移到 SQLite 的脚本？**
**[Q] Database migration: Is a script needed to migrate from existing filesystem data to SQLite?**

**[答] 不需要迁移，这是一个新项目，没有迁移功能。**
**[A] No migration needed, this is a new project, no migration functionality.**

---

**[问] 图片文件是否仍然存储在文件系统中，数据库只存储路径？**
**[Q] Are image files still stored in the filesystem, with only paths stored in the database?**

**[答] 是的，图片存储在文件系统中，数据库只存储路径。**
**[A] Yes, images are stored in the filesystem, the database only stores paths.**

---

**[问] 登录页面的设计风格？**
**[Q] Login page design style?**

**[答] 简洁、现代、与主应用一致。**
**[A] Clean, modern, consistent with the main application.**

---

**[问] 用户管理界面放在哪里（独立页面、设置菜单、顶部导航栏）？**
**[Q] Where to place the user management interface (independent page, settings menu, top navigation bar)?**

**[答] 可以设计一个管理按钮，点击后进入管理功能，或者弹出子菜单后进入管理功能，用户管理和提示词管理都是其中的子功能。**
**[A] You can design an admin button, click to enter admin functions, or pop up a submenu to enter admin functions. User management and prompt management are both sub-functions.**

---

**[问] 提示词管理界面放在哪里？**
**[Q] Where to place the prompt management interface?**

**[答] 同上，在管理功能的子菜单中。**
**[A] Same as above, in the submenu of admin functions.**

---

**[问] 是否需要显示当前登录用户信息（如用户名）？**
**[Q] Is it necessary to display current logged-in user information (such as username)?**

**[答] 是的，需要显示当前用户的登录信息。**
**[A] Yes, need to display current user's login information.**

---

**[问] 不同类型的用户（普通用户和管理员）是否使用同一个前端项目？**
**[Q] Do different types of users (regular users and administrators) use the same frontend project?**

**[答] 是的，不同类型的用户使用同一个frontend project，同样的地址访问。不同用户显示的功能或者菜单项目不同而已。**
**[A] Yes, different types of users use the same frontend project, accessed via the same URL. Different users just see different functions or menu items.**

---

**[问] 提示词版本历史记录需要保存哪些信息？**
**[Q] What information needs to be saved in prompt version history?**

**[答] 提示词内容、创建时间、创建人。**
**[A] Prompt content, creation time, creator.**

---

**[问] 提示词版本历史记录是否需要支持回滚到历史版本？**
**[Q] Does prompt version history need to support rollback to historical versions?**

**[答] 需要。**
**[A] Yes.**

---

**[问] 提示词版本历史记录是否需要显示修改人和修改时间？**
**[Q] Does prompt version history need to display modifier and modification time?**

**[答] 需要。**
**[A] Yes.**

---

**[问] 图片占位符的动态表示：在提示词中如何处理不定数量的图片？是在提示词中使用一个通用占位符（如 `{images}`），然后系统自动将所有图片插入？还是使用循环语法？**
**[Q] Dynamic representation of image placeholders: How to handle variable number of images in prompts? Use a generic placeholder in the prompt (such as `{images}`), then the system automatically inserts all images? Or use loop syntax?**

**[答] 使用通用占位符 `{images}`，系统自动将所有图片插入到提示词中。**
**[A] Use generic placeholder `{images}`, the system automatically inserts all images into the prompt.**

---

**[问] 普通用户是否可以修改自己的密码？**
**[Q] Can regular users modify their own passwords?**

**[答] 可以。**
**[A] Yes.**

---

**[问] 管理员修改用户密码时，是否需要验证管理员自己的密码？**
**[Q] When administrators modify user passwords, do they need to verify their own password?**

**[答] 简单一点吧，不需要了。**
**[A] Keep it simple, not needed.**

---

**[问] 用户被禁用后，是否立即踢出所有已登录的设备？**
**[Q] After a user is disabled, are they immediately kicked out of all logged-in devices?**

**[答] 不需要禁用功能，存在用户就是有效，除非管理员删除用户。**
**[A] No disable function needed, existing users are valid unless deleted by administrators.**

---

**[问] 用户被删除后，该用户的 Session 数据如何处理？是否一并删除？**
**[Q] After a user is deleted, how is the user's Session data handled? Is it also deleted?**

**[答] 是的，一并删除，包括数据和文件。**
**[A] Yes, also deleted, including data and files.**

---

**[问] 定时清理任务的执行时间是每天固定时间（如凌晨 2 点）还是每隔固定间隔（如每 24 小时）？**
**[Q] Is the scheduled cleanup task executed at a fixed time each day (such as 2 AM) or at fixed intervals (such as every 24 hours)?**

**[答] 每10分钟执行一次。**
**[A] Execute every 10 minutes.**

---

**[问] 定时清理任务的配置（清理周期）是通过配置文件、环境变量还是数据库配置表？**
**[Q] Is the scheduled cleanup task configuration (cleanup cycle) through configuration file, environment variables, or database configuration table?**

**[答] 配置文件**
**[A] Configuration file**

---

**[问] 是否需要提供手动触发清理任务的功能（如管理员界面的"立即清理"按钮）？**
**[Q] Is functionality needed to manually trigger cleanup tasks (such as an "immediate cleanup" button in the admin interface)?**

**[答] 好主意，提供吧。这属于用户的功能，触发时仅仅立即清理当前用户的部分。自动运行的当然是清理所有用户的。**
**[A] Good idea, provide it. This is a user function, when triggered it only immediately cleans the current user's part. The automatic run of course cleans all users.**

---

**[问] Session 列表是否需要分页功能？**
**[Q] Does the Session list need pagination functionality?**

**[答] 不需要，并不会太多。**
**[A] Not needed, there won't be too many.**

---

**[问] Session 列表是否需要搜索功能（如按标题搜索）？**
**[Q] Does the Session list need search functionality (such as search by title)?**

**[答] 不需要，并不会太多。**
**[A] Not needed, there won't be too many.**

---

**[问] Session 列表是否需要筛选功能（如按平台筛选）？**
**[Q] Does the Session list need filtering functionality (such as filter by platform)?**

**[答] 不需要，并不会太多。**
**[A] Not needed, there won't be too many.**

---

**[问] 用户列表是否需要分页功能？**
**[Q] Does the user list need pagination functionality?**

**[答] 不需要，并不会太多。**
**[A] Not needed, there won't be too many.**

---

**[问] 用户列表是否需要搜索功能（如按用户名搜索）？**
**[Q] Does the user list need search functionality (such as search by username)?**

**[答] 需要，模糊检索。**
**[A] Yes, fuzzy search.**

---

**[问] 提示词历史记录列表是否需要分页功能？**
**[Q] Does the prompt history list need pagination functionality?**

**[答] 不需要，并不会太多。**
**[A] Not needed, there won't be too many.**

---

**[问] 数据库初始化时，是否需要自动创建内置用户（test/test 和 admin/admin）？**
**[Q] During database initialization, should built-in users (test/test and admin/admin) be automatically created?**

**[答] 需要**
**[A] Yes**

---

**[问] 数据库初始化时，是否需要自动创建默认的提示词模板？**
**[Q] During database initialization, should default prompt templates be automatically created?**

**[答] 需要**
**[A] Yes**

---

**[问] 是否需要提供数据库备份和恢复功能？**
**[Q] Is database backup and recovery functionality needed?**

**[答] 不需要**
**[A] Not needed**

---

**[问] 登录失败是否需要限制尝试次数（如 5 次失败后锁定账户）？**
**[Q] Should login attempts be limited on failure (such as locking account after 5 failures)?**

**[答] 不需要**
**[A] Not needed**

---

**[问] 是否需要记录用户的登录日志（登录时间、IP 地址等）？**
**[Q] Should user login logs be recorded (login time, IP address, etc.)?**

**[答] 需要。**
**[A] Yes.**

---

**[问] 配置文件的格式是什么（YAML、JSON、INI）？**
**[Q] What is the format of the configuration file (YAML, JSON, INI)?**

**[答] yaml**
**[A] yaml**

---

**[问] 配置文件中需要包含哪些配置项？**
**[Q] What configuration items need to be included in the configuration file?**

**[答] 你按照实际情况自己设计**
**[A] Design according to actual situation**

---

**[问] 是否需要在管理员界面提供配置管理功能？**
**[Q] Is configuration management functionality needed in the admin interface?**

**[答] 不用。**
**[A] Not needed.**

---

**[问] 提示词中的 `{images}` 占位符，系统如何将图片插入？是将图片转换为 base64 编码插入，还是使用图片 URL？**
**[Q] For the `{images}` placeholder in prompts, how does the system insert images? Convert images to base64 encoding for insertion, or use image URLs?**

**[答] 我不知道。看你的设计了，你最终如何提交给大模型了。最终使用Claude4.5 Sonent这个模型，用Cross Region Inference**
**[A] I don't know. Depends on your design, how you ultimately submit to the large model. Finally use the Claude 4.5 Sonnet model, with Cross Region Inference**

---

**[问] 用户修改自己的密码时，是否需要验证旧密码？**
**[Q] When users modify their own password, is old password verification needed?**

**[答] 需要。**
**[A] Yes.**

---

**[问] 管理员是否可以查看所有用户的 Session 列表？**
**[Q] Can administrators view all users' Session lists?**

**[答] 不可以。暂时不用这么复杂，每个用户都智能管理自己的session即可。管理员不看用户session**
**[A] No. Don't need it to be that complex for now, each user just manages their own sessions intelligently. Administrators don't view user sessions**

---

**[问] 管理员是否可以删除其他用户的 Session？**
**[Q] Can administrators delete other users' Sessions?**

**[答] 不可以。暂时不用这么复杂，每个用户都智能管理自己的session即可。管理员不看用户session**
**[A] No. Don't need it to be that complex for now, each user just manages their own sessions intelligently. Administrators don't view user sessions**

---

**[问] 提示词历史记录是否需要支持删除功能？**
**[Q] Does prompt history need to support delete functionality?**

**[答] 不支持。**
**[A] Not supported.**

---

**[问] 登录日志是否需要在界面上展示？如果需要，是管理员可见还是用户自己可见？**
**[Q] Do login logs need to be displayed in the interface? If so, visible to administrators or to users themselves?**

**[答] 不需要。**
**[A] Not needed.**

---

**[问] 登录日志是否需要定期清理？**
**[Q] Do login logs need to be regularly cleaned up?**

**[答] 自动rotate，按照大小吧，logging自带功能**
**[A] Auto-rotate, by size, using logging's built-in functionality**

---

**[问] Session 创建时，如果用户没有上传图片，是否允许创建？**
**[Q] When creating a Session, if the user hasn't uploaded images, is creation allowed?**

**[答] 当然允许，这很正常。**
**[A] Of course allowed, this is normal.**

---

**[问] 评论生成时，如果没有图片，提示词中的 `{images}` 占位符如何处理？**
**[Q] When generating comments, if there are no images, how is the `{images}` placeholder in prompts handled?**

**[答] 替换称为类似于"没有图片"的标记，你可以用某一个记号。**
**[A] Replace with a marker similar to "no image", you can use a certain symbol.**

---

**[问] 是否需要限制用户可以创建的 Session 数量？**
**[Q] Is it necessary to limit the number of Sessions users can create?**

**[答] 不用**
**[A] Not needed**

---

**[问] 是否需要限制单个用户的存储空间（图片总大小）？**
**[Q] Is it necessary to limit individual user storage space (total image size)?**

**[答] 不用**
**[A] Not needed**

---

**[问] 图片上传失败时的处理策略是什么？是否允许部分图片上传成功？**
**[Q] What is the handling strategy when image upload fails? Is partial image upload success allowed?**

**[答] 上传失败就重试几次，允许最终失败，允许部分成功**
**[A] Retry a few times on upload failure, allow final failure, allow partial success**

---

**[问] 是否需要对上传的图片进行格式验证和安全检查？**
**[Q] Is format validation and security checking needed for uploaded images?**

**[答] 不需要**
**[A] Not needed**

---

**[问] 前端路由模式使用 hash 模式还是 history 模式？**
**[Q] Should frontend routing mode use hash mode or history mode?**

**[答] hash**
**[A] hash**

---

**[问] 是否需要提供多语言支持？**
**[Q] Is multi-language support needed?**

**[答] 不需要，中文即可。**
**[A] Not needed, Chinese is sufficient.**

---

**[问] 错误信息是否需要国际化？**
**[Q] Do error messages need internationalization?**

**[答] 不需要，中文即可。**
**[A] Not needed, Chinese is sufficient.**

---
