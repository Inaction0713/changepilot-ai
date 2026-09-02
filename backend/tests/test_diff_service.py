from changepilot.schemas.diff import ChangeType
from changepilot.services.diff_service import compare_prds


def test_compare_prds_detects_section_changes() -> None:
    before_document = """
# 订单需求 V1

## 审批规则

所有订单需要人工审批。

## 旧功能

系统支持旧功能。

## 说明

这部分没有变化。
"""

    after_document = """
# 订单需求 V2

## 审批规则

低于 1000 元的订单自动通过。

## 说明

这部分没有变化。

## 审计记录

系统记录审批过程。
"""

    result = compare_prds(before_document, after_document)
    changes = {change.section: change for change in result.changes}

    assert len(changes) == 3

    assert changes["审批规则"].change_type == ChangeType.MODIFIED
    assert changes["审批规则"].before == "所有订单需要人工审批。"
    assert changes["审批规则"].after == "低于 1000 元的订单自动通过。"

    assert changes["旧功能"].change_type == ChangeType.REMOVED
    assert changes["旧功能"].before == "系统支持旧功能。"
    assert changes["旧功能"].after is None

    assert changes["审计记录"].change_type == ChangeType.ADDED
    assert changes["审计记录"].before is None
    assert changes["审计记录"].after == "系统记录审批过程。"

    assert "说明" not in changes
