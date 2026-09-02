from enum import StrEnum

# 校验数据结构
from pydantic import BaseModel


# 只允许新增、删除和修改三种变化。
class ChangeType(StrEnum):
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"


# 一条具体变化，包括章节、变化类型、修改前和修改后。
class DiffItem(BaseModel):
    section: str
    change_type: ChangeType
    before: str | None = None
    after: str | None = None


# 一次完整比较产生的所有变化。
class DiffResult(BaseModel):
    changes: list[DiffItem]
