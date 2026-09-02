"""比较修改前后的 PRD 文档，找出新增、删除和修改的章节。"""

from changepilot.schemas.diff import ChangeType, DiffItem, DiffResult


def _parse_sections(document: str) -> dict[str, str]:
    """把 Markdown 文档转换成字典。

    输入：

        ## 审批规则
        人工审批
        ## 说明
        没有变化

    输出：

        {
            "审批规则": "人工审批",
            "说明": "没有变化",
        }
    """
    # 一开始，还没有解析出任何章节：{}
    sections: dict[str, str] = {}
    current_section: str | None = None
    current_lines: list[str] = []

    # splitlines() 把文档拆成一行一行，然后按顺序循环。
    for raw_line in document.splitlines():
        line = raw_line.strip()

        if line.startswith("## "):
            # 第一次读到 "## 审批规则" 时，current_section 是 None，不执行保存。
            # 后来读到 "## 说明" 时，先把上一章保存成：
            # sections["审批规则"] = "人工审批"
            if current_section is not None:
                sections[current_section] = "\n".join(current_lines)

            # "## 审批规则" -> "审批规则"
            current_section = line.removeprefix("## ").strip()
            current_lines = []
        elif current_section is not None and line:
            # 读到 "人工审批" 后：current_lines = ["人工审批"]
            current_lines.append(line)

    # 最后一章后面没有新标题来触发保存，所以在循环结束后单独保存它。
    # 此时会得到 sections["说明"] = "没有变化"
    if current_section is not None:
        sections[current_section] = "\n".join(current_lines)

    return sections


def compare_prds(before_document: str, after_document: str) -> DiffResult:
    """比较新旧文档；接口层调用的就是这个函数。"""

    # 第 1 步：把两篇 Markdown 文档变成字典。
    # 假设执行后得到：
    # before_sections = {
    #     "审批规则": "人工审批",
    #     "旧功能": "支持旧功能",
    #     "说明": "没有变化",
    # }
    # after_sections = {
    #     "审批规则": "自动审批",
    #     "说明": "没有变化",
    #     "审计记录": "记录审批过程",
    # }
    before_sections = _parse_sections(before_document)
    after_sections = _parse_sections(after_document)

    # 第 2 步：拿到旧文档的所有标题，相当于 TS 的 Object.keys(beforeSections)。
    # section_order = ["审批规则", "旧功能", "说明"]
    section_order = list(before_sections)

    # 第 3 步：找出只在新文档里的标题，这里只有 "审计记录"，追加到末尾。
    # section_order 变成 ["审批规则", "旧功能", "说明", "审计记录"]
    section_order.extend(
        section for section in after_sections if section not in before_sections
    )

    # 第 4 步：准备一个空列表，用来存放比较出来的变化。
    changes: list[DiffItem] = []

    # 第 5 步：按照 section_order，一个标题一个标题地比较。
    for section in section_order:
        # 例如 section 是 "旧功能" 时：
        # before_content = "支持旧功能"
        # after_content = None（新文档中找不到这个标题）
        before_content = before_sections.get(section)
        after_content = after_sections.get(section)

        # "审计记录"：旧文档里没有 -> 新增
        if before_content is None:
            changes.append(
                DiffItem(
                    section=section,
                    change_type=ChangeType.ADDED,
                    after=after_content,
                )
            )
        # "旧功能"：新文档里没有 -> 删除
        elif after_content is None:
            changes.append(
                DiffItem(
                    section=section,
                    change_type=ChangeType.REMOVED,
                    before=before_content,
                )
            )
        # "审批规则"：两边都有，但 "人工审批" != "自动审批" -> 修改
        elif before_content != after_content:
            changes.append(
                DiffItem(
                    section=section,
                    change_type=ChangeType.MODIFIED,
                    before=before_content,
                    after=after_content,
                )
            )

        # "说明"：两边都是 "没有变化"，上面三个条件都不满足，不记录。

    # 第 6 步：changes 中现在有“修改、删除、新增”三项，包装后返回给接口。
    return DiffResult(changes=changes)
