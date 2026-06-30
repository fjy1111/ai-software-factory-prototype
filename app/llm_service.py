import os
from pathlib import Path
import requests
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')
DEEPSEEK_API_KEY=os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_URL=os.getenv("DEEPSEEK_API_URL")
DEEPSEEK_MODEL=os.getenv("DEEPSEEK_MODEL")
if DEEPSEEK_API_KEY:
    DEEPSEEK_API_KEY = DEEPSEEK_API_KEY.strip()

if DEEPSEEK_API_URL:
    DEEPSEEK_API_URL = DEEPSEEK_API_URL.strip()

if DEEPSEEK_MODEL:
    DEEPSEEK_MODEL = DEEPSEEK_MODEL.strip()

def build_requirement_analysis_prompt(user_requirement:str):
    prompt = f"""
    你是一名软件工厂系统分析师，擅长把用户的自然语言需求拆解成软件项目设计。

    请根据下面的软件需求，进行需求分析。

    【用户需求】
    {user_requirement}

    请严格按照下面格式输出：

    一、需求概述
    用简洁语言说明这个系统要解决什么问题。

    二、核心功能模块
    列出系统应该包含的主要功能模块。

    三、用户角色
    说明系统可能有哪些用户角色。

    四、主要业务流程
    用步骤说明用户如何使用这个系统。

    五、数据对象初步分析
    说明系统中可能需要保存哪些核心数据。

    六、初步技术建议
    从后端、前端、数据库三个方面给出简单建议。

    要求：
    1. 适合基础较弱的开发者理解。
    2. 不要写太空泛。
    3. 不要直接生成代码，今天只做需求分析。
    """
    return prompt

def call_deepseek_api(prompt):
    if not DEEPSEEK_API_KEY:
        return "DeepSeek API Key 未配置，请检查 .env 文件中的 DEEPSEEK_API_KEY。"

    if not DEEPSEEK_API_URL:
        return "DeepSeek API URL 未配置，请检查 .env 文件中的 DEEPSEEK_API_URL。"

    if not DEEPSEEK_MODEL:
        return "DeepSeek 模型名未配置，请检查 .env 文件中的 DEEPSEEK_MODEL。"

    headers={
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload={
        "model":DEEPSEEK_MODEL,
        "messages":[
            {
                "role": "system",
                "content": "你是一名软件工厂系统分析师，回答要清晰、具体，适合初学者理解。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature":0.3,
        "max_tokens":1800
    }
    try:
        response=requests.post(url=DEEPSEEK_API_URL,headers=headers,json=payload,timeout=60)
        response.raise_for_status()
        data=response.json()
        return data["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError:
        return f"DeepSeek API HTTP 错误：{response.status_code}\n{response.text}"

    except requests.exceptions.Timeout:
        return "DeepSeek API 调用超时，请稍后重试。"

    except requests.exceptions.RequestException as e:
        return f"DeepSeek API 请求失败：{e}"

    except KeyError:
        return f"DeepSeek API 返回格式异常：{response.text}"


def build_module_design_prompt(user_requirement:str,requirement_analysis:str):
    prompt = f"""
    你是一名软件工厂系统设计师，擅长根据需求分析结果拆分软件功能模块。

请根据【用户原始需求】和【需求分析结果】，设计系统的功能模块。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

请严格按照下面格式输出：

一、系统总体说明
简要说明这个系统的主要目标。

二、功能模块列表
请列出系统需要包含的功能模块。

三、每个模块的功能说明
对每个模块分别说明：
1. 模块名称
2. 模块作用
3. 主要功能点
4. 输入数据
5. 输出结果

四、模块之间的关系
说明这些模块之间如何配合完成整个系统。

要求：
1. 不要生成代码。
2. 内容要适合初学者理解。
3. 模块不要设计得过于复杂。
4. 适合后续用 FastAPI + MySQL + HTML 页面实现。
"""
    return prompt

def build_database_design_prompt(user_requirement:str,requirement_analysis:str,module_design:str):
    prompt=f"""
你是一名后端数据库设计师，擅长根据软件需求设计 MySQL 数据表。

请根据下面内容，为系统设计数据库表。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

请严格按照下面格式输出：

一、数据库设计说明
说明为什么需要这些数据表。

二、数据表设计
请用清晰的表结构形式列出每张表，包括：
1. 表名
2. 字段名
3. 字段类型
4. 是否必填
5. 字段说明

三、表之间的关系
说明不同数据表之间的关系，例如一对多、多对一。

四、适合 SQLAlchemy 的模型设计建议
说明后续 models.py 中可以定义哪些类。

要求：
1. 以 MySQL 为目标数据库。
2. 字段设计不要太复杂。
3. 适合初学者用 SQLAlchemy 实现。
4. 不要直接生成完整代码。
"""
    return prompt

def build_api_design_prompt(
        user_requirement:str,
        requirement_analysis:str,
        module_design:str,
        database_design:str
):
    prompt=f"""
你是一名 FastAPI 后端接口设计师，擅长根据系统需求设计后端接口。

请根据下面内容，为系统设计后端接口。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

【数据库设计】
{database_design}

请严格按照下面格式输出：

一、接口设计说明
说明后端接口的整体设计思路。

二、接口列表
请列出每个接口，包括：
1. 接口名称
2. 请求路径
3. 请求方法 GET 或 POST
4. 请求参数
5. 返回结果
6. 对应功能模块

三、核心业务流程接口顺序
说明用户完成主要功能时，会依次调用哪些接口。

四、FastAPI 实现建议
说明后续 main.py 中可以写哪些路由。

要求：
1. 路由命名要简单清楚。
2. 适合 FastAPI 初学者实现。
3. 不要直接生成完整代码。
"""
    return prompt
def build_page_design_prompt(
        user_requirement:str,
        requirement_analysis:str,
        module_design:str,
        api_design:str
):
    prompt=f"""
你是一名前端页面设计师，擅长为 FastAPI + Jinja2 项目设计简单清晰的 HTML 页面。

请根据下面内容，为系统设计前端页面。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

【接口设计】
{api_design}

请严格按照下面格式输出：

一、页面设计说明
说明系统需要哪些页面。

二、页面列表
请列出每个页面，包括：
1. 页面名称
2. 页面文件名
3. 页面作用
4. 需要展示的数据
5. 需要提交的表单字段
6. 对应后端接口

三、页面跳转流程
说明用户从首页开始如何跳转到其他页面。

四、Jinja2 模板实现建议
说明后续 templates 目录中可以创建哪些 HTML 文件。

要求：
1. 页面设计要简单。
2. 适合 HTML + Jinja2 实现。
3. 不要使用复杂前端框架。
4. 不要直接生成完整代码。
"""
    return prompt

def build_code_generation_prompt(
        user_requirement:str,
        requirement_analysis:str,
        module_design:str,
        database_design:str,
        api_design:str,
        page_design:str
):
    prompt=f"""
你是一名 AI 软件工厂代码生成助手，擅长根据系统设计生成 FastAPI + MySQL + Jinja2 项目的代码草稿。

请根据下面的软件需求和系统设计，生成一份适合初学者参考的代码草稿。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

【数据库设计】
{database_design}

【后端接口设计】
{api_design}

【前端页面设计】
{page_design}

请严格按照下面格式输出：

一、项目目录结构
请给出推荐的项目目录结构，例如：
app/
templates/
static/
.env
requirements.txt

二、database.py 代码草稿
生成数据库连接相关代码，要求：
1. 使用 SQLAlchemy
2. 使用 MySQL
3. 通过 .env 读取 DATABASE_URL
4. 包含 engine、SessionLocal、Base、get_db

三、models.py 代码草稿
根据数据库设计生成 SQLAlchemy 模型代码。
要求：
1. 字段不要太复杂
2. 适合 MySQL
3. 适合初学者理解

四、main.py 代码草稿
根据接口设计生成 FastAPI 路由代码。
要求：
1. 包含首页路由
2. 包含新增、查询、详情、修改、删除等核心路由
3. 使用 Depends(get_db)
4. 使用 Form 接收表单数据
5. 使用 TemplateResponse 返回页面

五、HTML 页面代码草稿
根据页面设计生成简单 HTML 页面代码。
要求：
1. 使用 Jinja2 语法
2. 页面简单即可
3. 包含表单提交和列表展示

六、运行说明
说明如何安装依赖、配置 .env、启动项目、访问页面。

七、需要人工检查和修改的地方
说明生成的代码有哪些地方需要开发者自己检查，例如：
1. 字段名是否和数据库一致
2. 路由是否和页面 action 一致
3. 模型字段是否过多或过少
4. 是否需要增加错误处理

要求：
1. 代码要尽量完整，但要明确说明这是代码草稿，不保证直接复制就能完全运行。
2. 不要生成复杂权限系统。
3. 不要使用 Vue、React 等复杂前端框架。
4. 代码风格要适合 FastAPI 初学者学习。
"""
    return prompt

def build_test_cases_prompt(
    user_requirement: str,
    requirement_analysis: str,
    module_design: str,
    database_design: str,
    api_design: str,
    page_design: str,
    code_result: str
) -> str:
    """
    构造测试用例生成 Prompt。
    """
    prompt = f"""
你是一名软件测试工程师，擅长根据软件需求、系统设计和代码草稿生成测试用例。

请根据下面的软件项目信息，生成一份适合初学者理解和执行的测试用例。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

【数据库设计】
{database_design}

【后端接口设计】
{api_design}

【前端页面设计】
{page_design}

【代码草稿】
{code_result}

请严格按照下面格式输出：

一、测试目标
说明本系统测试主要验证什么。

二、功能测试用例
请用表格形式列出测试用例，字段包括：
1. 用例编号
2. 测试模块
3. 测试场景
4. 前置条件
5. 操作步骤
6. 预期结果

三、异常测试用例
列出用户输入为空、数据不存在、重复提交、非法参数等异常情况。

四、边界测试用例
列出字段长度、空值、极端输入、查询不到数据等边界情况。

五、接口测试建议
根据接口设计，说明每个核心接口应该如何测试。

六、数据库验证点
说明测试时应该在数据库中检查哪些表和字段。

七、人工测试流程建议
用简单步骤说明初学者应该如何从页面开始测试整个系统。

要求：
1. 不要写自动化测试代码。
2. 测试用例要具体，不要空泛。
3. 适合 FastAPI + MySQL + HTML 项目。
4. 输出内容要清晰，方便复制到文档中。
"""
    return prompt

def build_readme_prompt(
    user_requirement: str,
    requirement_analysis: str,
    module_design: str,
    database_design: str,
    api_design: str,
    page_design: str,
    code_result: str,
    test_cases: str
) -> str:
    """
    构造 README 生成 Prompt。
    """
    prompt = f"""
你是一名软件项目文档工程师，擅长为 FastAPI 项目编写 README 文档。

请根据下面的软件项目信息，生成一份 README 草稿。

【用户原始需求】
{user_requirement}

【需求分析结果】
{requirement_analysis}

【功能模块设计】
{module_design}

【数据库设计】
{database_design}

【后端接口设计】
{api_design}

【前端页面设计】
{page_design}

【代码草稿】
{code_result}

【测试用例】
{test_cases}

请严格按照下面格式输出：

# 项目名称
根据用户需求给出一个合适的项目名称。

## 一、项目简介
说明这个系统是做什么的，解决什么问题。

## 二、主要功能
列出系统的主要功能模块。

## 三、技术栈
说明项目可能使用的技术，例如：
- FastAPI
- MySQL
- SQLAlchemy
- Jinja2
- HTML
- Python-dotenv

## 四、项目目录结构
给出推荐的项目目录结构。

## 五、数据库设计说明
简要说明主要数据表和字段。

## 六、后端接口说明
列出主要接口，包括请求路径、请求方式和功能说明。

## 七、页面说明
说明每个 HTML 页面对应的功能。

## 八、运行步骤
包括：
1. 创建 conda 环境或激活环境
2. 安装依赖
3. 配置 .env
4. 创建 MySQL 数据库
5. 启动 FastAPI
6. 浏览器访问地址

## 九、测试说明
说明如何根据测试用例进行人工测试。

## 十、注意事项
列出初学者运行项目时容易遇到的问题。

要求：
1. README 要适合放到 GitHub。
2. 内容要清楚、实用。
3. 不要写得太空泛。
4. 不要假设项目已经非常完善，要说明这是代码草稿或原型系统。
"""
    return prompt





