# 轻智体 —— 轻量级 AI 校园互助小程序

> 微信小程序 + Flask + MySQL + DeepSeek 大模型，把「校园互助」这条链路用 AI 打通：一句话发布 → 智能匹配 → AI 答疑 → AI 生成评价。

## 项目简介

轻智体是一款深度融合 DeepSeek 大语言模型的微信小程序，面向高校学生提供轻量级、智能化的任务发布与接单服务。用户只需用自然语言描述需求（或直接语音输入），AI 即可自动解析并生成结构化任务信息，同时提供基于协同过滤与语义理解的混合推荐，内置 AI 对话助手随时解答疑问，完成交易后还可使用 AI 一键生成真实评价。项目旨在用 AI 技术让校园互助更简单、更高效、更智能。

## 核心功能

1. **智能任务生成** —— 语音 / 文字输入，AI 自动提取标题、标签、酬劳、地点
2. **混合智能推荐** —— 标签协同过滤 + DeepSeek 语义相似度融合，解决冷启动
3. **AI 对话助手** —— 内嵌于任务详情页，支持多轮上下文对话，即时答疑
4. **智能评价生成** —— 交易完成后 AI 自动生成评语，提升评价率与社区可信度
5. **用户偏好自学习** —— 接单后自动更新标签权重，推荐越来越懂你
6. **多角色切换演示** —— 一键切换发布者 / 接单者，方便评审现场体验

## 技术栈

| 层次 | 技术 |
|---|---|
| 前端 | 微信小程序原生框架（WXML / WXSS / JS） |
| 后端 | Python Flask + DBUtils 连接池 + PyMySQL |
| 数据库 | MySQL 8.0 |
| AI 服务 | DeepSeek 大模型 API（任务抽取、语义嵌入、对话生成） |
| 推荐算法 | Jaccard 相似度 + 余弦语义相似度加权融合 |
| 部署 | 支持局域网 / 公网，轻量级一键启动 |

## 目录结构

```
backend/                    # 后端代码
├── app.py                  # Flask 主应用，全部 API 接口
├── config.py               # 配置（数据库、AI 密钥，全部从环境变量读取）
├── requirements.txt        # Python 依赖清单
├── .env.example            # 环境变量模板
└── init.sql                # 数据库初始化 SQL 脚本
miniprogram/                # 小程序前端
├── app.js / app.json / app.wxss
└── pages/                  # 6 个页面
    ├── index/              # 任务大厅 + AI 推荐区
    ├── publish/            # AI 智能发布页
    ├── my_tasks/           # 我的任务与评价
    ├── profile/            # 个人中心
    ├── ai_chat/            # AI 对话助手
    └── map/                # 任务地图（实时位置 + 路线）
docs/                       # 项目文档、答辩 PPT、演示视频
```

## 环境要求

- Python 3.9+、MySQL 5.7+（或 MariaDB 10.3+）
- 微信开发者工具（最新稳定版）
- DeepSeek API Key（需自行申请）

## 快速开始

**1. 数据库初始化**

启动 MySQL，执行 `backend/init.sql` 创建库表并插入测试用户。

**2. 配置环境变量**（密钥不入库，全部走环境变量）

```bash
cd backend
cp .env.example .env      # 填写 MYSQL_*/WX_APPID/WX_SECRET/DEEPSEEK_API_KEY
```

或直接在系统里设置 `MYSQL_PASSWORD`、`DEEPSEEK_API_KEY` 等变量。

**3. 启动后端**

```bash
pip install -r requirements.txt
python app.py            # 看到 Running on http://0.0.0.0:5000 即成功
```

**4. 运行小程序**

用微信开发者工具打开 `miniprogram/` 目录，在 `app.js` 中把 `apiBase` 改成后端实际地址，勾选「不校验合法域名」后编译运行。

## 测试用户

系统内置两个测试账号（通过登录接口自动识别）：用户 1 为发布者，用户 2 为接单者。可在「个人」页面一键切换，完整演示业务流程。

## 主要 API 接口

| 接口 | 方法 | 说明 |
|---|---|---|
| `/api/login` | POST | 登录（返回用户 ID） |
| `/api/tasks` | GET | 获取任务列表（支持偏好排序） |
| `/api/tasks` | POST | 发布任务 |
| `/api/tasks/<id>/take` | POST | 接单 |
| `/api/tasks/<id>/complete` | POST | 标记完成 |
| `/api/my/tasks` | GET | 我的任务（发布 + 接单） |
| `/api/evaluate` | POST | 评价 |
| `/api/recommend/cf` | GET | 协同过滤推荐 |
| `/api/ai/parse_task` | POST | AI 任务解析 |
| `/api/ai/chat` | POST | AI 对话助手 |
| `/api/ai/evaluate_text` | POST | AI 生成评价文本 |

## AI 功能技术说明

- **任务抽取**：Few-shot 提示工程，一次性提取标题、描述、标签、酬劳、地点
- **语义推荐**：调用 DeepSeek Embedding 生成文本向量，计算余弦相似度
- **对话助手**：基于系统上下文的多轮对话，限制回答范围保证安全
- **智能评价**：给定任务内容生成自然流畅的评价建议，用户可修改后提交
- **稳定性**：所有 AI 调用均设置 5 秒超时与离线规则兜底

## 作品特色

- **AI 全链路覆盖**：输入 → 匹配 → 咨询 → 评价，每个环节都有 AI 参与
- **可解释推荐**：推荐卡片显示匹配度百分比及推荐理由
- **零成本冷启动**：新用户接一个任务后立即获得个性化推荐
- **轻量可复制**：后端仅需 Python + MySQL，高校均可快速部署

## 文档

- `docs/项目文档.docx` —— 需求分析、系统设计、算法说明
- `docs/答辩PPT.pptx` —— 项目答辩材料
- `docs/演示视频.mp4` —— 功能演示录屏
- `docs/源代码使用说明.docx` —— 源码说明

## 安全说明

仓库中不含任何真实密钥：`backend/config.py` 中的数据库密码、微信 AppSecret、DeepSeek API Key 均从环境变量读取，请参考 `backend/.env.example` 自行配置。
