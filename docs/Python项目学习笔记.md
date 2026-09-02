# ChangePilot Python 项目学习笔记

## 使用方法

这份文档不追求覆盖全部 Python，只记录 ChangePilot 实际使用过的知识。

每个知识点需要回答：

1. 它解决了什么问题？
2. 项目中的哪段代码使用了它？
3. 如果修改它，会影响什么测试？

## 1. 字符串 `str`

字符串用于保存 PRD 原始文本、章节名称和章节内容。

```python
document: str
current_section: str | None
```

当前使用的字符串方法：

| 方法 | 作用 |
|---|---|
| `splitlines()` | 将多行文本拆成一行一行 |
| `strip()` | 删除一行两侧的空格 |
| `startswith("## ")` | 判断这一行是不是二级标题 |
| `removeprefix("## ")` | 删除标题前面的 `## ` |
| `"\n".join(lines)` | 将多行内容重新组合成文本 |

## 2. 列表 `list`

列表用于保存有顺序的一组数据。

```python
current_lines: list[str] = []
changes: list[DiffItem] = []
```

常用操作：

```python
current_lines.append(line)
changes.append(diff_item)
section_order.extend(new_sections)
```

- `append()`：添加一个元素。
- `extend()`：把一组元素加入列表。
- 列表会保留元素顺序。

## 3. 字典 `dict`

字典使用“键—值”的方式保存数据。

```python
sections: dict[str, str] = {}
```

在 Diff 中：

- 键：章节名称，例如 `审批规则`。
- 值：章节内容。

示例：

```python
{
    "审批规则": "所有订单需要人工审批。",
    "通知": "审批后发送站内消息。",
}
```

使用字典的原因是可以根据章节名称快速找到对应内容：

```python
before_content = before_sections.get(section)
```

## 4. `None`

`None` 表示“当前没有值”。

```python
current_section: str | None = None
```

在 Diff 中：

- `before_content is None`：旧版本不存在这个章节，属于新增。
- `after_content is None`：新版本不存在这个章节，属于删除。

判断 `None` 推荐使用：

```python
value is None
value is not None
```

## 5. 函数

函数把一段具有明确职责的逻辑包装起来。

```python
def _parse_sections(document: str) -> dict[str, str]:
```

它的含义：

- 输入：一份字符串形式的 PRD。
- 工作：将 Markdown 拆成章节。
- 输出：章节名称和章节内容组成的字典。

```python
def compare_prds(
    before_document: str,
    after_document: str,
) -> DiffResult:
```

它的含义：

- 输入：修改前和修改后的两份 PRD。
- 工作：比较两份 PRD 的章节。
- 输出：结构化的 Diff 结果。

函数名前面的下划线：

```python
_parse_sections
```

表示它是模块内部使用的辅助函数，不是主要的对外业务入口。这是 Python 命名约定，不是强制权限控制。

## 6. 类型标注

类型标注用于说明变量、参数和返回值应该是什么类型。

```python
document: str
current_lines: list[str]
sections: dict[str, str]
current_section: str | None
```

函数返回值：

```python
def compare_prds(...) -> DiffResult:
```

类型标注的价值：

- 帮助开发者理解代码。
- 帮助编辑器发现错误。
- 让函数的输入和输出更明确。
- 提高面试时的可解释性。

## 7. `for` 循环

循环用于依次处理一组数据。

```python
for raw_line in document.splitlines():
    line = raw_line.strip()
```

这里表示：把 PRD 拆成多行，然后逐行检查。

```python
for section in section_order:
```

这里表示：依次比较每个章节。

## 8. `if`、`elif`

条件语句根据不同情况执行不同逻辑。

```python
if before_content is None:
    # 新增
elif after_content is None:
    # 删除
elif before_content != after_content:
    # 修改
```

判断顺序是：

1. 旧版本没有，新版本有：新增。
2. 旧版本有，新版本没有：删除。
3. 两边都有但内容不同：修改。
4. 内容相同：不输出变化。

## 9. 类和枚举

### `StrEnum`

```python
class ChangeType(StrEnum):
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
```

枚举限制变化类型只能是预先定义的值，避免出现：

```text
add
new
created
increase
```

等不统一的表达。

### Pydantic `BaseModel`

```python
class DiffItem(BaseModel):
    section: str
    change_type: ChangeType
    before: str | None = None
    after: str | None = None
```

Pydantic 用于：

- 校验数据结构。
- 将 Python 对象转换成 JSON。
- 生成 FastAPI 接口文档。
- 防止字段名称和类型混乱。

## 10. 模块与导入

```python
from changepilot.schemas.diff import ChangeType, DiffItem, DiffResult
```

项目中的职责划分：

```text
main.py       HTTP 接口入口
schemas/      输入和输出的数据结构
services/     业务逻辑
tests/        自动化测试
```

拆分的目的是让接口、数据结构和业务算法可以独立修改和测试。

## 11. 推导式

测试中使用了字典推导式：

```python
changes = {change.section: change for change in