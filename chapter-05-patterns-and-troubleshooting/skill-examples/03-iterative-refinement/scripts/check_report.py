"""
scripts/check_report.py
report-generator スキルの品質チェックスクリプト。
レポートの品質を自動評価してスコアと問題点を返します。

使い方:
  python scripts/check_report.py --input draft_v1.md
"""

import sys
import re
import json
import argparse
from pathlib import Path


REQUIRED_SECTIONS = ["executive summary", "conclusion", "data", "概要", "結論", "まとめ"]
MIN_WORD_COUNT = 300


def check_report(content: str) -> dict:
    """レポートの品質をチェックして結果を返す"""
    issues = []
    score = 100
    lines = content.splitlines()

    # 必須セクションの確認
    content_lower = content.lower()
    found_sections = [s for s in REQUIRED_SECTIONS if s in content_lower]
    if not found_sections:
        issues.append({"type": "missing_section", "detail": "主要セクション（概要/Executive Summary/結論）がありません"})
        score -= 20

    # 文字数チェック
    word_count = len(content.replace("\n", " ").split())
    if word_count < MIN_WORD_COUNT:
        issues.append({"type": "too_short", "detail": f"文字数が少なすぎます: {word_count} 語（最低 {MIN_WORD_COUNT} 語）"})
        score -= 15

    # 見出しレベルの一貫性
    headings = [l for l in lines if l.startswith("#")]
    if headings:
        levels = [len(h) - len(h.lstrip("#")) for h in headings]
        if levels[0] != 1:
            issues.append({"type": "heading_structure", "detail": "最初の見出しが H1 ではありません"})
            score -= 10

    # 数値に単位が付いているか（簡易チェック）
    bare_numbers = []
    for i, line in enumerate(lines, 1):
        matches = re.findall(r'\b\d+(?:\.\d+)?\b', line)
        for m in matches:
            # 単位なしの数値（行番号・バージョン番号は除外）
            context = line[max(0, line.find(m)-5):line.find(m)+len(m)+5]
            if not re.search(r'[\w%円ドル万億kb|MB|GB件個本回年月日時分秒]', context[len(m):]):
                bare_numbers.append(i)
                break
    if bare_numbers:
        issues.append({"type": "no_units", "lines": bare_numbers[:3], "detail": "単位のない数値があります"})
        score -= 5 * min(len(bare_numbers), 3)

    return {
        "score": max(0, score),
        "issues": issues,
        "word_count": word_count,
        "sections_found": found_sections,
    }


def main():
    parser = argparse.ArgumentParser(description="レポートの品質チェック")
    parser.add_argument("--input", required=True, help="チェックするファイルのパス")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.exists():
        print(json.dumps({"error": f"ファイルが見つかりません: {path}"}, ensure_ascii=False))
        sys.exit(1)

    content = path.read_text(encoding="utf-8")
    result = check_report(content)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["score"] >= 90 else 1)


if __name__ == "__main__":
    main()
