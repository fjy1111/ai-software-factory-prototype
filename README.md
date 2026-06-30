# AI 软件工厂原型系统

## 一、项目简介

本项目是一个基于 FastAPI、MySQL、DeepSeek API 和 LangGraph 的 AI 软件工厂原型系统。

用户可以在网页中输入一个自然语言软件需求，例如“我要做一个图书管理系统”或“我要做一个任务管理系统”。系统会调用大模型自动完成需求分析、功能模块设计、数据库设计、后端接口设计、前端页面设计、代码草稿生成、测试用例生成和 README 文档生成，并将生成结果保存到 MySQL 数据库中。

本项目的目标不是直接生成一个完全可上线的软件系统，而是模拟“AI 软件工厂”从需求到设计、代码、测试和文档的自动化流程，帮助初学者理解软件开发流程与大模型应用开发。

---

## 二、项目功能

本项目支持两种生成模式：

### 1. 分步生成模式

用户输入软件需求后，可以按步骤依次生成：

1. 需求分析
2. 功能模块设计
3. 数据库设计
4. 后端接口设计
5. 前端页面设计
6. 代码草稿
7. 测试用例
8. README 草稿

这种模式适合学习和调试，可以清楚看到每一步的输入和输出。

### 2. LangGraph 一键生成模式

用户输入软件需求后，可以通过 LangGraph 一键执行完整 AI 软件工厂流水线：

```text
用户需求
↓
需求分析节点
↓
功能模块设计节点
↓
数据库设计节点
↓
接口设计节点
↓
页面设计节点
↓
代码生成节点
↓
测试用例生成节点
↓
README 生成节点
↓
保存到 MySQL
```

这种模式更适合项目演示，体现 AI 软件工厂流水线的整体效果。

---

## 三、技术栈

后端：

* Python
* FastAPI
* Uvicorn
* SQLAlchemy
* PyMySQL

数据库：

* MySQL

前端：

* HTML
* Jinja2 模板

大模型：

* DeepSeek API

工作流编排：

* LangGraph

配置管理：

* python-dotenv

---

## 四、项目目录结构

```text
AI 软件工厂原型系统/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── llm_service.py
│   └── graph_service.py
├── templates/
│   ├── index.html
│   ├── result.html
│   ├── design_result.html
│   ├── code_result.html
│   ├── test_readme_result.html
│   ├── graph_result.html
│   ├── history.html
│   └── detail.html
├── static/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 五、核心文件说明

### app/main.py

FastAPI 项目主入口，负责定义网页路由和整体业务流程。

主要功能包括：

* 首页展示
* 接收用户软件需求
* 调用 DeepSeek 生成需求分析
* 生成系统设计
* 生成代码草稿
* 生成测试用例和 README
* 执行 LangGraph 一键流水线
* 查询历史记录和详情

### app/database.py

负责连接 MySQL 数据库。

主要内容包括：

* 读取 `.env` 中的 `DATABASE_URL`
* 创建 SQLAlchemy engine
* 创建 SessionLocal
* 定义 Base
* 提供 get_db 数据库会话依赖

### app/models.py

定义数据库表模型。

核心表为：

```text
software_factory_records
```

主要字段包括：

* user_requirement：用户原始需求
* requirement_analysis：需求分析结果
* module_design：功能模块设计
* database_design：数据库设计
* api_design：接口设计
* page_design：页面设计
* code_result：代码草稿
* test_cases：测试用例
* readme_result：README 草稿
* created_at：创建时间

### app/llm_service.py

负责 Prompt 构造和 DeepSeek API 调用。

主要功能包括：

* 构造需求分析 Prompt
* 构造功能模块设计 Prompt
* 构造数据库设计 Prompt
* 构造接口设计 Prompt
* 构造页面设计 Prompt
* 构造代码生成 Prompt
* 构造测试用例 Prompt
* 构造 README Prompt
* 调用 DeepSeek API 获取结果

### app/graph_service.py

负责 LangGraph 工作流编排。

主要内容包括：

* 定义 SoftwareFactoryState
* 定义各个 LangGraph 节点
* 构建 AI 软件工厂流水线
* 执行完整生成流程

---

## 六、数据库设计

本项目使用 MySQL 保存每次生成记录。

核心表：

```text
software_factory_records
```

字段说明：

| 字段名                  | 说明               |
| -------------------- | ---------------- |
| id                   | 主键，自增编号          |
| user_requirement     | 用户输入的软件需求        |
| requirement_analysis | AI 生成的需求分析       |
| module_design        | AI 生成的功能模块设计     |
| database_design      | AI 生成的数据库设计      |
| api_design           | AI 生成的后端接口设计     |
| page_design          | AI 生成的前端页面设计     |
| code_result          | AI 生成的代码草稿       |
| test_cases           | AI 生成的测试用例       |
| readme_result        | AI 生成的 README 草稿 |
| created_at           | 创建时间             |

---

## 七、运行环境

建议使用：

* Windows
* Conda
* Python 3.10
* MySQL 8.x

---

## 八、安装和运行步骤

### 1. 克隆项目

```bash
git clone https://github.com/你的用户名/ai-software-factory-prototype.git
cd ai-software-factory-prototype
```

### 2. 创建或激活 conda 环境

如果已经有环境：

```bash
conda activate agent
```

如果需要新建环境：

```bash
conda create -n agent python=3.10
conda activate agent
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 创建 MySQL 数据库

进入 MySQL 后执行：

```sql
CREATE DATABASE ai_software_factory
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_unicode_ci;
```

### 5. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
copy .env.example .env
```

然后修改 `.env`，填写自己的 MySQL 密码和 DeepSeek API Key。

示例：

```env
DATABASE_URL=mysql+pymysql://root:123456@127.0.0.1:3306/ai_software_factory?charset=utf8mb4

DEEPSEEK_API_KEY=你的真实DeepSeek API Key
DEEPSEEK_API_URL=https://api.deepseek.com/chat/completions
DEEPSEEK_MODEL=deepseek-v4-pro
```

### 6. 启动项目

```bash
uvicorn app.main:app --reload
```

如果 8000 端口被占用，可以换端口：

```bash
uvicorn app.main:app --reload --port 8080
```

### 7. 浏览器访问

```text
http://127.0.0.1:8000/
```

或者：

```text
http://127.0.0.1:8080/
```

---

## 九、使用说明

### 分步生成模式

1. 在首页输入软件需求
2. 点击“分步模式：先生成需求分析”
3. 查看需求分析结果
4. 点击“继续生成系统设计”
5. 点击“继续生成代码草稿”
6. 点击“继续生成测试用例和 README”
7. 在详情页查看完整记录

### LangGraph 一键生成模式

1. 在首页输入软件需求
2. 点击“LangGraph 一键生成完整方案”
3. 等待系统自动执行完整流水线
4. 查看完整生成结果
5. 在历史记录页面查看保存的数据

---

## 十、示例需求

可以输入以下需求进行测试：

```text
我要做一个图书管理系统，支持添加图书、查看图书列表、搜索图书、借阅图书、归还图书。
```

```text
我要做一个任务管理系统，支持添加任务、设置截止时间、修改任务状态、查看任务列表、删除任务。
```

```text
我要做一个宿舍报修系统，支持学生提交报修申请、管理员查看报修列表、修改处理状态、查看历史报修记录。
```

---

## 十一、常见问题

### 1. `.env` 没有配置导致 DeepSeek 调用失败

请检查 `.env` 中是否存在：

```env
DEEPSEEK_API_KEY
DEEPSEEK_API_URL
DEEPSEEK_MODEL
```

### 2. MySQL 连接失败

请检查：

* MySQL 是否启动
* 数据库是否已经创建
* 用户名和密码是否正确
* `DATABASE_URL` 格式是否正确

### 3. Unknown column 报错

如果修改了 `models.py`，但 MySQL 表是旧版本创建的，可能会出现：

```text
Unknown column 'test_cases'
Unknown column 'readme_result'
```

原因是：

```text
Base.metadata.create_all(bind=engine) 不会自动给已有表新增字段。
```

学习阶段可以直接删除旧表重建：

```sql
DROP TABLE software_factory_records;
```

然后重启项目，让程序重新创建表。

如果需要保留数据，可以手动执行：

```sql
ALTER TABLE software_factory_records
ADD COLUMN test_cases TEXT NULL,
ADD COLUMN readme_result TEXT NULL;
```

### 4. favicon.ico 404

浏览器自动请求网站图标，如果项目没有配置 favicon，会出现：

```text
GET /favicon.ico 404
```

这个不影响项目运行。

### 5. LangGraph 节点名错误

如果出现：

```text
Found edge ending at unknown node
```

请检查 `graph_service.py` 中 `add_node()` 和 `add_edge()` 的节点名称是否完全一致。

---

## 十二、项目特点

本项目的特点是：

1. 使用自然语言作为软件需求输入
2. 使用 DeepSeek 生成软件开发各阶段内容
3. 使用 MySQL 保存完整生成记录
4. 支持分步生成，便于学习和调试
5. 支持 LangGraph 一键流水线，便于演示
6. 覆盖需求、设计、代码、测试、文档等软件开发流程

---

## 十三、项目定位

本项目是一个学习型 AI 软件工厂原型系统，主要用于理解：

* FastAPI 后端开发
* MySQL 数据持久化
* 大模型 API 调用
* Prompt 工程
* LangGraph 工作流编排
* AI 辅助软件开发流程

本项目生成的代码草稿仅作为参考，不保证直接复制后可以完整运行。真实开发中仍需要人工检查、修改和测试。

---

## 十四、后续优化方向

后续可以继续优化：

1. 增加导出 Markdown 功能
2. 增加复制代码按钮
3. 增加重新生成某一部分的功能
4. 增加页面美化和 CSS 样式
5. 增加 Alembic 数据库迁移
6. 增加用户登录功能
7. 增加生成结果下载功能
8. 增加更细粒度的 LangGraph 节点
9. 增加异常处理和日志记录
10. 增加自动化测试功能
