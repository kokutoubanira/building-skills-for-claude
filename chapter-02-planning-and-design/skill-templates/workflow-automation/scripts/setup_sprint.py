"""
workflow-automation/scripts/setup_sprint.py
=============================================
SKILL.md の指示に従ってスプリント計画を処理するスクリプト。
Claude が `scripts/setup_sprint.py` を呼び出したときに使用される。

使い方（Claude が実行する想定）:
  python scripts/setup_sprint.py \
    --capacity-json '{"members":[{"name":"田中","days":10},{"name":"鈴木","days":8}],"velocity_per_day":5}' \
    --backlog-json '[{"title":"ログイン修正","type":"bug","estimate":8},{"title":"新機能","type":"feature","estimate":13}]'

直接実行（サンプルデータ付き）:
  python chapter-02-planning-and-design/skill-templates/workflow-automation/scripts/setup_sprint.py --demo
"""

import argparse
import json
from dataclasses import dataclass, field
from typing import Literal


# ──────────────────────────────────────────────
# データモデル
# ──────────────────────────────────────────────

@dataclass
class TeamMember:
    name: str
    days: int
    velocity_per_day: int = 5

    @property
    def capacity(self) -> int:
        return self.days * self.velocity_per_day


@dataclass
class BacklogItem:
    title: str
    type: Literal["bug", "feature", "documentation", "tech-debt", "other"] = "other"
    estimate: int = 0
    priority: Literal["must-have", "should-have", "nice-to-have"] = "should-have"
    assignee: str = ""


# ──────────────────────────────────────────────
# スプリント計画ロジック
# ──────────────────────────────────────────────

def calculate_team_capacity(members: list[TeamMember]) -> dict:
    """チームの合計キャパシティを計算する"""
    breakdown = {m.name: m.capacity for m in members}
    total = sum(breakdown.values())
    return {"total": total, "breakdown": breakdown, "recommended_load": int(total * 0.85)}


def auto_prioritize(items: list[BacklogItem]) -> list[BacklogItem]:
    """タイプに基づいて自動的に優先度を付ける"""
    priority_map = {
        "bug": "must-have",
        "tech-debt": "should-have",
        "feature": "should-have",
        "documentation": "nice-to-have",
        "other": "nice-to-have",
    }
    for item in items:
        item.priority = priority_map.get(item.type, "should-have")
    return items


def build_sprint(
    capacity: dict,
    items: list[BacklogItem],
    members: list[TeamMember],
) -> dict:
    """キャパシティ内でスプリントを構成する"""
    priority_order = {"must-have": 0, "should-have": 1, "nice-to-have": 2}
    sorted_items = sorted(items, key=lambda x: priority_order[x.priority])

    sprint_items: list[BacklogItem] = []
    deferred_items: list[BacklogItem] = []
    used_points = 0
    load_limit = capacity["recommended_load"]

    # ラウンドロビンで担当者を割り当て
    member_names = [m.name for m in members]
    member_idx = 0

    for item in sorted_items:
        if used_points + item.estimate <= load_limit:
            if not item.assignee and member_names:
                item.assignee = member_names[member_idx % len(member_names)]
                member_idx += 1
            sprint_items.append(item)
            used_points += item.estimate
        else:
            deferred_items.append(item)

    utilization = (used_points / capacity["total"] * 100) if capacity["total"] > 0 else 0

    return {
        "sprint_items": sprint_items,
        "deferred_items": deferred_items,
        "used_points": used_points,
        "total_capacity": capacity["total"],
        "utilization_pct": round(utilization, 1),
        "capacity_breakdown": capacity["breakdown"],
    }


def format_sprint_plan(result: dict) -> str:
    """スプリント計画を Markdown 形式でフォーマットする"""
    lines = [
        "# スプリント計画",
        "",
        "## 📊 キャパシティサマリー",
        "",
        "| メンバー | キャパシティ |",
        "|---------|-------------|",
    ]

    for name, pts in result["capacity_breakdown"].items():
        lines.append(f"| {name} | {pts} pt |")

    lines += [
        "",
        f"| 合計 | **{result['total_capacity']} pt** |",
        f"| 推奨負荷 (85%) | **{int(result['total_capacity'] * 0.85)} pt** |",
        f"| 計画ポイント | **{result['used_points']} pt** |",
        f"| 稼働率 | **{result['utilization_pct']}%** |",
        "",
        "---",
        "",
        "## ✅ スプリント対象タスク",
        "",
        "| タスク | 種類 | ポイント | 優先度 | 担当者 |",
        "|--------|------|----------|--------|--------|",
    ]

    priority_emoji = {
        "must-have": "🔴",
        "should-have": "🟡",
        "nice-to-have": "🟢",
    }

    for item in result["sprint_items"]:
        emoji = priority_emoji.get(item.priority, "⚪")
        lines.append(
            f"| {item.title} | {item.type} | {item.estimate} pt "
            f"| {emoji} {item.priority} | {item.assignee or '未割当'} |"
        )

    if result["deferred_items"]:
        lines += [
            "",
            "---",
            "",
            "## ⏭️ 次スプリントへ持越し",
            "",
            "| タスク | 種類 | ポイント | 理由 |",
            "|--------|------|----------|------|",
        ]
        for item in result["deferred_items"]:
            lines.append(
                f"| {item.title} | {item.type} | {item.estimate} pt | キャパシティ超過 |"
            )

    if result["utilization_pct"] > 100:
        lines += [
            "",
            "> ⚠️ **警告**: キャパシティを超過しています。タスクを見直してください。",
        ]
    elif result["utilization_pct"] < 60:
        lines += [
            "",
            "> 💡 **ヒント**: 稼働率が低めです。バックログから追加タスクを検討できます。",
        ]

    return "\n".join(lines)


# ──────────────────────────────────────────────
# サンプルデータ
# ──────────────────────────────────────────────

DEMO_CAPACITY = {
    "members": [
        {"name": "田中", "days": 10},
        {"name": "鈴木", "days": 8},
        {"name": "山本", "days": 5},
    ],
    "velocity_per_day": 5,
}

DEMO_BACKLOG = [
    {"title": "ログイン機能のバグ修正", "type": "bug", "estimate": 5},
    {"title": "決済フローの改修", "type": "feature", "estimate": 21},
    {"title": "ダッシュボード新規開発", "type": "feature", "estimate": 34},
    {"title": "APIドキュメント更新", "type": "documentation", "estimate": 8},
    {"title": "検索パフォーマンス改善", "type": "tech-debt", "estimate": 13},
    {"title": "メール通知テンプレート", "type": "feature", "estimate": 8},
    {"title": "アクセシビリティ対応", "type": "feature", "estimate": 13},
]


# ──────────────────────────────────────────────
# メイン処理
# ──────────────────────────────────────────────

def run(capacity_data: dict, backlog_data: list) -> None:
    members = [
        TeamMember(
            name=m["name"],
            days=m["days"],
            velocity_per_day=capacity_data.get("velocity_per_day", 5),
        )
        for m in capacity_data["members"]
    ]

    items = [
        BacklogItem(
            title=b["title"],
            type=b.get("type", "other"),
            estimate=b.get("estimate", 0),
            priority=b.get("priority", "should-have"),
            assignee=b.get("assignee", ""),
        )
        for b in backlog_data
    ]

    items = auto_prioritize(items)
    capacity = calculate_team_capacity(members)
    result = build_sprint(capacity, items, members)
    print(format_sprint_plan(result))

    # JSON サマリーも出力（Claude が読み取れるように）
    summary = {
        "status": "ok",
        "sprint_items_count": len(result["sprint_items"]),
        "deferred_items_count": len(result["deferred_items"]),
        "used_points": result["used_points"],
        "total_capacity": result["total_capacity"],
        "utilization_pct": result["utilization_pct"],
    }
    print("\n```json")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("```")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="スプリント計画のキャパシティ計算とタスク割り当てを行います",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # デモデータで実行
  python setup_sprint.py --demo

  # JSON データを渡して実行
  python setup_sprint.py \\
    --capacity-json '{"members":[{"name":"田中","days":10}],"velocity_per_day":5}' \\
    --backlog-json '[{"title":"バグ修正","type":"bug","estimate":8}]'
        """,
    )
    parser.add_argument("--demo", action="store_true", help="デモデータで実行する")
    parser.add_argument("--capacity-json", default="", help="チームキャパシティの JSON 文字列")
    parser.add_argument("--backlog-json", default="", help="バックログアイテムの JSON 文字列")

    args = parser.parse_args()

    if args.demo:
        run(DEMO_CAPACITY, DEMO_BACKLOG)
    elif args.capacity_json and args.backlog_json:
        capacity_data = json.loads(args.capacity_json)
        backlog_data = json.loads(args.backlog_json)
        run(capacity_data, backlog_data)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
