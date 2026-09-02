# ChangePilot AI｜项目结构与代码讲解

> 面向第一次接触前后端项目的学习者。本文以当前仓库中的真实代码为准，解释已经完成的步骤、每个目录的职责、一次请求如何运行，以及为什么采用这种结构。

## 1. 先理解这个项目是什么

ChangePilot AI 不是一个文件，而是由多个部分共同组成的系统：

- **前端页面**：接收用户输入并展示结果。
- **后端接口**：接收前端请求并返回 JSON。
- **业务逻辑**：真正执行 PRD 版本比较。
- **数据结构**：规定请求和响应必须长什么样。
- **自动化测试**：证明已有功能没有被改坏。

目前已经完成第一个最小闭环：输入两版 Markdown 文档，后端识别章节变化并返回结构化 JSON。

```mermaid
flowchart LR
    U[浏览器] -->|访问 localhost:5173| V[Vite 前端服务器]
    V -->|代理 /api 请求| F[FastAPI 服务器 8000]
    F --> R[API 路由]
    R --> E[分析接口]
    E --> P[Pydantic 数据校验]
    P --> S[Diff Service]
    S --> O[DiffResult]
    O -->|转换为 JSON| U
```

## 2. 当前已经完成的步骤

1. 使用 `uv` 创建 Python 后端项目。
2. 使用 FastAPI 创建 `/health` 健康检查。
3. 定义 Diff 输入和输出的数据结构。
4. 编写确定性 Diff 业务逻辑。
5. 创建 `POST /api/v1/analyses/preview` 接口。
6. 编写 Service 测试和 API 测试。
7. 使用 Swagger 手动调用接口。
8. 使用 Vite 创建 React 前端。
9. 配置 Vite，把 `/api` 请求代理到 FastAPI。

## 3. 最外层目录

```text
changepilot-ai/
├─ backend/
├─ frontend/
├─ samples/
├─ docs/
├─ README.md
└─ .gitignore
```

### `backend`

Python 后端，负责：

- 接收 HTTP 请求；
- 校验输入数据；
- 执行业务逻辑；
- 将来连接数据库和 AI；
- 返回结构化 JSON。

### `frontend`

React 前端，负责：

- 显示页面；
- 接收用户输入；
- 调用后端 API；
- 展示 Diff 结果；
- 将来展示问答、引用和影响报告。

### `samples`

存放 `prd-v1.md`、`prd-v2.md` 等模拟文档，方便演示和重复测试，也避免使用真实客户资料。

### `docs`

存放开发记录、学习笔记、工程规范和项目说明。这些文件帮助人理解项目，但不参与程序运行。

## 4. 后端目录

```text
backend/
├─ pyproject.toml
├─ uv.lock
├─ src/
│  └─ changepilot/
│     ├─ main.py
│     ├─ api/
│     │  └─ v1/
│     │     ├─ router.py
│     │     └─ endpoints/
│     │        ├─ health.py
│     │        └─ analyses.py
│     ├─ schemas/
│     │  ├─ analysis.py
│     │  └─ diff.py
│     └─ services/
│        └─ diff_service.py
└─ tests/
   ├─ test_health.py
   ├─ test_analysis_api.py
   └─ test_diff_service.py
```

### `pyproject.toml`：Python 项目说明书

它告诉 Python 工具：

- 项目名称；
- Python 版本；
- 正式依赖和开发依赖；
- 使用哪个构建工具；
- FastAPI 应用入口。

例如：
* changepilot.main：Python 模块，对应文件 changepilot/main.py
* app：这个模块中名为 app 的变量，通常是 FastAPI 实例
```toml
[tool.fastapi]
entrypoint = "changepilot.main:app"

changepilot.main:app
        │          │
        │          └─ 找到变量 app
        └─ 导入 changepilot/main.py

```

它相当于告诉 FastAPI：

```python
from changepilot.main import app
```

因此可以直接执行：

```powershell
uv run fastapi dev
```

### `uv.lock`：依赖版本快照

`pyproject.toml` 描述项目需要哪些依赖，`uv.lock` 记录安装时最终选中的精确版本。

这样其他人重新安装项目时，可以获得尽量一致的环境。这个文件由 `uv` 自动维护，不需要手动编辑。

### `src/changepilot`：真正的 Python 程序包

使用 `src` 布局可以明确区分：

```text
backend/       项目配置、测试和说明
backend/src/   可以被 Python 导入的程序代码
```

`changepilot` 是 Python 包名，所以代码可以这样导入：

```python
from changepilot.main import app
```

### `__init__.py`

`__init__.py` 用来明确表示这个目录属于 Python 包。

有了对应的包结构，Python 才能稳定地执行：

```python
from changepilot.schemas.diff import DiffResult
```

当前大部分 `__init__.py` 可以保持为空。

## 5. `main.py`：创建和组装应用

文件：`backend/src/changepilot/main.py`

核心代码：

```python
def create_app() -> FastAPI:
    application = FastAPI(
        title="ChangePilot AI API",
        version="0.1.0",
    )
    application.include_router(api_router, prefix="/api/v1")
    return application


app = create_app()
```

它负责：

1. 创建 FastAPI 应用；
2. 设置应用名称和版本；
3. 注册 API 路由；
4. 生成 FastAPI 启动时使用的 `app` 对象。

这里不写 Diff 算法，因为 `main.py` 的职责只是组装应用。

使用 `create_app()` 函数也方便以后针对测试、开发和生产创建不同配置的应用。

## 6. `router.py`：API 总目录

文件：`backend/src/changepilot/api/v1/router.py`

```python
api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(analyses.router)
```

它集中注册当前 V1 版本下的接口模块。

未来可以继续添加：

```python
api_router.include_router(projects.router)
api_router.include_router(documents.router)
api_router.include_router(conversations.router)
```

这样可以避免 `main.py` 随着功能增加而变成一个很大的文件。

## 7. 一个 URL 是怎么组成的

当前分析接口地址：

```text
/api/v1/analyses/preview
```

它由三层路径组合：

```text
main.py:       /api/v1
analyses.py:   /analyses
接口函数:      /preview
────────────────────────
最终地址:      /api/v1/analyses/preview
```

其中 `v1` 表示 API 第一版。以后如果出现不兼容升级，可以新增 `/api/v2`，而不必立刻破坏旧客户端。

## 8. Endpoint：HTTP 边界

文件：`backend/src/changepilot/api/v1/endpoints/analyses.py`

```python
@router.post("/preview", response_model=DiffResult)
async def preview_analysis(
    request: AnalysisPreviewRequest,
) -> DiffResult:
    return compare_prds(
        before_document=request.before_document,
        after_document=request.after_document,
    )
```

### `@router.post("/preview")`

这是装饰器。它表示收到 `/preview` 的 POST 请求时，执行下面的函数。

这里使用 POST，是因为客户端要在请求正文中提交两份文档。

### `request: AnalysisPreviewRequest`

表示请求正文必须符合 `AnalysisPreviewRequest` 定义的数据结构。

### `response_model=DiffResult`

表示响应数据必须符合 `DiffResult`。

FastAPI 会自动完成：

- 输入校验；
- 输出校验；
- Python 对象到 JSON 的转换；
- Swagger 接口文档生成。

### 为什么 Endpoint 不直接写 Diff 算法

Endpoint 只负责：

```text
接收请求 → 调用业务逻辑 → 返回结果
```

真正的比较逻辑放在 Service 中。这样可以单独测试算法，也可以在未来被命令行、后台任务或其他接口复用。

## 9. Schema：数据合同

Schema 可以理解为前端和后端之间的数据合同。

### 请求 Schema

文件：`backend/src/changepilot/schemas/analysis.py`

```python
class AnalysisPreviewRequest(BaseModel):
    before_document: str = Field(min_length=1)
    after_document: str = Field(min_length=1)
```

它规定请求必须包含两个非空字符串：

```json
{
  "before_document": "旧版文档",
  "after_document": "新版文档"
}
```

如果某个字符串为空，Pydantic 校验失败，FastAPI 会自动返回 HTTP `422`。

### 响应 Schema

文件：`backend/src/changepilot/schemas/diff.py`

```python
class DiffResult(BaseModel):
    changes: list[DiffItem]
```

表示一次比较结果可以包含多条变化。

```python
class DiffItem(BaseModel):
    section: str
    change_type: ChangeType
    before: str | None = None
    after: str | None = None
```

`str | None` 表示这个字段可以是字符串，也可以为空。

例如新增内容没有旧值：

```json
{
  "section": "新功能",
  "change_type": "added",
  "before": null,
  "after": "系统支持自动审批。"
}
```

`ChangeType` 使用枚举限制变化类型只能是：

- `added`；
- `removed`；
- `modified`。

这可以避免出现 `add`、`new`、`新增` 等不统一的数据值。

## 10. Diff Service：真正的业务逻辑

文件：`backend/src/changepilot/services/diff_service.py`

业务逻辑分成两步。

### 第一步：将 Markdown 转成章节字典

输入：

```markdown
## 审批规则
所有订单需要人工审批。

## 说明
这是说明内容。
```

转换为：

```python
{
    "审批规则": "所有订单需要人工审批。",
    "说明": "这是说明内容。",
}
```

`_parse_sections()` 中的判断：

```python
if line.startswith("## "):
```

表示遇到 Markdown 二级标题时，新章节开始。

函数名前面的下划线：

```python
_parse_sections
```

是一种命名约定，表示它是模块内部使用的辅助函数。

### 第二步：比较两份章节字典

`compare_prds()` 逐个比较章节。

旧文档没有、新文档有：

```python
if before_content is None:
```

结果为 `added`。

旧文档有、新文档没有：

```python
elif after_content is None:
```

结果为 `removed`。

两边都有，但内容不同：

```python
elif before_content != after_content:
```

结果为 `modified`。

内容完全相同的章节不会加入 `changes`。

这属于**确定性 Diff**：相同输入永远得到相同结果，不需要 AI 猜测发生了什么变化。

### 当前算法的限制

- 只识别 `## ` 二级标题；
- 同名章节可能互相覆盖；
- 还没有句子级和单词级差异；
- 会忽略空行；
- 还没有处理没有标题的正文。

这些是后续迭代点，不是当前代码错误。

## 11. Tests：自动检查已有功能

### Service 单元测试

文件：`backend/tests/test_diff_service.py`

它直接调用：

```python
compare_prds(before_document, after_document)
```

它不经过 HTTP，只验证 Diff 算法。这叫单元测试。

### API 接口测试

文件：`backend/tests/test_analysis_api.py`

它模拟发送 HTTP 请求：

```python
client.post("/api/v1/analyses/preview", json={...})
```

它验证：

- URL 是否正确；
- 请求能否被解析；
- Endpoint 是否正确调用 Service；
- 返回结构是否正确；
- 空文档是否返回 `422`。

### 为什么两种测试都需要

如果 API 测试失败，但 Service 测试通过，问题通常出现在路由或数据校验。

如果 Service 测试也失败，问题通常出现在 Diff 算法。

拆开测试可以更快定位故障。

## 12. 前端结构

当前前端是 Vite 生成的 React + TypeScript 脚手架。

```text
frontend/
├─ package.json
├─ package-lock.json
├─ vite.config.ts
├─ index.html
└─ src/
   ├─ main.tsx
   ├─ App.tsx
   ├─ App.css
   └─ index.css
```

### `package.json`

它相当于前端的项目说明书，记录：

- 项目依赖；
- 开发依赖；
- 启动、检查和构建命令。

常用命令：

```powershell
npm run dev
npm run lint
npm run build
```

### `index.html → main.tsx → App.tsx`

前端启动链路：

```text
index.html
    ↓
main.tsx
    ↓
App.tsx
```

`main.tsx` 找到 `index.html` 中的：

```html
<div id="root"></div>
```

然后把 React 的 `<App />` 渲染进去。

`App.tsx` 当前仍然是 Vite 默认欢迎页面，下一步才会替换为文档对比页面。

## 13. Vite API 代理

文件：`frontend/vite.config.ts`

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://127.0.0.1:8000',
      changeOrigin: true,
    },
  },
}
```

前端运行在：

```text
http://localhost:5173
```

后端运行在：

```text
http://127.0.0.1:8000
```

代理允许 React 只发送：

```typescript
fetch('/api/v1/analyses/preview')
```

Vite 会在开发环境把请求转发到后端。

开发阶段使用 Vite 代理；未来 Docker 部署时，这个职责会交给 Nginx。

## 14. 为什么先做这么小的功能

项目没有一开始就同时加入 PostgreSQL、文件上传、AI、RAG、用户系统和 Docker，因为一次增加太多组件后，很难判断错误来自哪里。

现在采用的是垂直切片方式：

```text
一个输入
→ 一个接口
→ 一个业务逻辑
→ 一个结构化输出
→ 一组测试
→ 一次浏览器验证
```

确认这一条链路可靠后，再增加下一项功能。

这种方式的优点：

- 每一步都可以运行；
- 每一步都可以验证；
- 出错范围比较小；
- 学到的知识能立即用于项目；
- 不容易出现“目录很多，但没有功能能运行”的情况。

## 15. 当前常用命令

### 后端

```powershell
Set-Location "J:\Project\changepilot-ai\backend"

uv run fastapi dev
uv run pytest -q
uv run ruff check src tests
uv run ruff check src tests --fix
uv run ruff format src tests
```

### 前端

```powershell
Set-Location "J:\Project\changepilot-ai\frontend"

npm run dev
npm run lint
npm run build
```

### 本地地址

- React 页面：`http://localhost:5173`
- FastAPI Swagger：`http://127.0.0.1:8000/docs`
- 后端健康检查：`http://127.0.0.1:8000/api/v1/health`
- 经过 Vite 代理的健康检查：`http://localhost:5173/api/v1/health`

## 16. 当前项目状态

```text
后端健康检查：已完成
确定性 Diff Service：已完成
Diff API：已完成
后端自动化测试：已完成
Swagger 手动验证：已完成
React 脚手架：已完成
Vite API 代理：已完成
React 文档对比页面：尚未开始
数据库和持久化：尚未开始
AI 影响分析：尚未开始
RAG 文档问答：尚未开始
Docker 一键启动：尚未开始
```

## 17. 下一步学习顺序

下一步按以下顺序继续：

1. 在前端定义与 Pydantic Schema 对应的 TypeScript 类型。
2. 创建独立的 API 请求函数。
3. 创建两版文档输入框。
4. 调用 `/api/v1/analyses/preview`。
5. 展示 Loading、Success 和 Error 状态。
6. 按 `added`、`removed`、`modified` 展示结果。

先把前后端对比流程完整展示在页面上，再进入 PostgreSQL、文件上传和 AI。
