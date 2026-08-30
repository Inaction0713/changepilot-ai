# Git Commit Message 学习指南

## 1. Commit Message 是什么

Commit Message 用来说明一次 Git 提交完成了什么工作。

推荐格式：

```text
类型: 简短说明
```

例如：

```text
feat: add health check endpoint
```

意思是：这次提交新增了健康检查接口。

## 2. 常用类型

| 类型 | 含义 | 使用场景 |
|---|---|---|
| `feat` | 新增功能 | 新增接口、页面或业务能力 |
| `fix` | 修复问题 | 修复 Bug 或错误行为 |
| `docs` | 修改文档 | README、说明文档 |
| `test` | 修改测试 | 新增或调整自动化测试 |
| `build` | 构建与依赖 | 修改依赖、构建工具 |
| `chore` | 项目维护 | 初始化项目、忽略规则 |
| `refactor` | 代码重构 | 改结构但不改变功能 |
| `style` | 格式调整 | 排版、空格、导入顺序 |
| `perf` | 性能优化 | 提升速度或减少资源使用 |
| `ci` | 自动化流程 | 修改持续集成或部署配置 |
| `testdata` | 测试数据 | 添加演示或测试输入数据 |

`testdata` 是项目自定义类型，不属于标准 Conventional Commits，但含义明确。

## 3. 如何选择类型

```text
新增能力       → feat
修复问题       → fix
只改文档       → docs
只改测试       → test
调整依赖       → build
日常维护       → chore
改结构不改功能 → refactor
只调整格式     → style
```

## 4. 编写原则

### 使用英文动词原形

推荐：

```text
feat: add comparison endpoint
fix: handle empty input
docs: explain local development
```

不推荐：

```text
feat: added comparison endpoint
fix: fixed bug
```

### 简短说明完成了什么

推荐：

```text
feat: add health check endpoint
```

不推荐：

```text
update files
change code
fix something
```

### 一次提交只表达一件完整的事情

一个理想提交应该同时包含完成该功能所需的：

- 代码
- 测试
- 必要文档

但不要把多个不相关的功能放进同一次提交。

## 5. ChangePilot 示例

```text
chore: add repository ignore rules
docs: define product scope
testdata: add sample PRD versions
chore: initialize Python backend package
build: add backend dependencies
feat: add health check endpoint
```

## 6. 提交前检查

```powershell
git status
git diff
git add <需要提交的文件>
git diff --cached
git commit -m "类型: 简短说明"
git status
```

每条命令的作用：

- `git status`：查看当前有哪些文件发生变化。
- `git diff`：查看尚未暂存的具体修改。
- `git add`：选择要放进本次提交的文件。
- `git diff --cached`：检查即将提交的内容。
- `git commit`：保存一个版本节点。
- 最后的 `git status`：确认提交后仓库是否干净。

## 7. 可选的模块范围

项目变大后，可以在类型后标注影响模块：

```text
feat(api): add PRD comparison endpoint
fix(parser): handle empty document
docs(backend): explain local startup
```

当前项目还比较小，可以先使用简单格式：

```text
类型: 简短说明
```