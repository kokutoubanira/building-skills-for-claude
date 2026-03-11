"""
scripts/extract_action_items.py
Meeting Notes Assistant スキルのサポートスクリプト。
テキストからアクションアイテムを抽出します。

使い方（Claude から呼び出し）:
  python scripts/extract_action_items.py --input notes.txt
"""

import sys
import re
import argparse
from pathlib import Path


# アクションアイテムを示すパターン（日本語・英語）
ACTION_PATTERNS = [
    r'(.+)さんが(.+)する',
    r'(.+)が(.+)を担当',
    r'TODO[：:]\s*(.+)',
    r'Action[：:]\s*(.+)',
    r'(.+)までに(.+)',
    r'\[ \]\s*(.+)',           # チェックボックス形式
    r'- (.+)する$',
    r'・(.+)をお願い',
]


def extract_action_items(text: str) -> list[dict]:
    """テキストからアクションアイテムを抽出する"""
    items = []
    lines = text.splitlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        for pattern in ACTION_PATTERNS:
            match = re.search(pattern, line)
            if match:
                items.append({
                    "raw": line,
                    "extracted": match.group(0),
                    "owner": "[要確認]",
                    "deadline": "[要確認]",
                })
                break

    return items


def format_as_markdown_table(items: list[dict]) -> str:
    """アクションアイテムをMarkdownテーブル形式に変換する"""
    if not items:
        return "_アクションアイテムは見つかりませんでした_"

    lines = [
        "| # | タスク | 担当者 | 期限 | ステータス |",
        "|---|--------|--------|------|-----------|",
    ]
    for i, item in enumerate(items, 1):
        task = item["extracted"][:60]
        owner = item["owner"]
        deadline = item["deadline"]
        lines.append(f"| {i} | {task} | {owner} | {deadline} | 未着手 |")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="会議メモからアクションアイテムを抽出")
    parser.add_argument("--input", required=True, help="入力テキストファイルのパス")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"エラー: ファイルが見つかりません: {input_path}")
        sys.exit(1)

    text = input_path.read_text(encoding="utf-8")
    items = extract_action_items(text)

    print(f"## 📌 アクションアイテム（{len(items)}件）\n")
    print(format_as_markdown_table(items))


if __name__ == "__main__":
    main()
