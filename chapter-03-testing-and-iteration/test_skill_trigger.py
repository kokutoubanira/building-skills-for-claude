"""
Chapter 03 - test_skill_trigger.py
=====================================
スキルの description を読み込み、トリガーテストを実行します。

テスト内容:
  - Should Trigger クエリ: スキルが関連すると Claude が判断するか
  - Should NOT Trigger クエリ: 無関係なクエリを正しく除外するか

使い方:
  python chapter-03-testing-and-iteration/test_skill_trigger.py \
    --skill <スキルフォルダパス> \
    --test-suite <テストケースJSONパス>

例:
  python chapter-03-testing-and-iteration/test_skill_trigger.py ^
    --skill chapter-02-planning-and-design/skill-templates/workflow-automation ^
    --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json

GitHub Copilot ヒント:
  このファイルを開いて Ctrl+I を押し、
  「テスト結果をCSVに出力する機能を追加して」と入力してみよう。
"""

import sys
import os
import json
import argparse
from pathlib import Path

# .env 読み込み
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass


def parse_skill_description(skill_folder: Path) -> str:
    """SKILL.md から description を抽出する"""
    skill_md = skill_folder / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"SKILL.md が見つかりません: {skill_md}")

    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()

    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md に YAML frontmatter がありません")

    in_frontmatter = False
    collecting_desc = False
    desc_lines = []
    indent_threshold = 0

    for i, line in enumerate(lines):
        stripped = line.strip()

        if i == 0 and stripped == "---":
            in_frontmatter = True
            continue

        if in_frontmatter and stripped == "---":
            break

        if in_frontmatter:
            if stripped.startswith("description:"):
                value = stripped[len("description:"):].strip()
                if value in ("|", ">", "|-", ">-", ""):
                    collecting_desc = True
                    indent_threshold = len(line) - len(line.lstrip()) + 2
                else:
                    desc_lines = [value.strip('"').strip("'")]
                    break
            elif collecting_desc:
                indent = len(line) - len(line.lstrip()) if line.strip() else 0
                if line.strip() == "" or indent >= indent_threshold:
                    desc_lines.append(stripped)
                else:
                    break

    return " ".join(desc_lines).strip()


def test_trigger_with_api(query: str, skill_description: str, skill_name: str) -> bool:
    """
    Anthropic API を使って、クエリがスキルをトリガーするか判定する。
    実際の Claude.ai の動作をシミュレーションする。
    """
    try:
        import anthropic
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key or api_key.startswith("sk-ant-your"):
            return _test_trigger_heuristic(query, skill_description)

        client = anthropic.Anthropic(api_key=api_key)

        system = f"""You are evaluating whether a user query should trigger a Claude skill.

The skill has this description:
---
{skill_description}
---

When asked about a user query, respond with ONLY "YES" if the skill should be triggered,
or "NO" if it should not. No explanation needed."""

        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            system=system,
            messages=[{"role": "user", "content": f'Should this skill trigger for the query: "{query}"?'}],
            max_tokens=10,
        )
        answer = response.content[0].text.strip().upper()
        return answer.startswith("Y")

    except Exception:
        return _test_trigger_heuristic(query, skill_description)


def _test_trigger_heuristic(query: str, description: str) -> bool:
    """
    API なしでトリガー判定を行うヒューリスティック（フォールバック）。
    description のキーワードとクエリを照合する。
    """
    desc_lower = description.lower()
    query_lower = query.lower()

    # description からトリガーフレーズを抽出
    trigger_keywords = []
    for phrase in ["use when", "when user", "use for"]:
        idx = desc_lower.find(phrase)
        if idx >= 0:
            trigger_part = desc_lower[idx:idx+200]
            # シングルクォートやダブルクォートで囲まれたフレーズを抽出
            import re
            phrases = re.findall(r"['\"]([^'\"]+)['\"]", trigger_part)
            trigger_keywords.extend(phrases)

    if not trigger_keywords:
        # フォールバック: description 全体のキーワードで照合
        words = [w for w in desc_lower.split() if len(w) > 4]
        trigger_keywords = words[:10]

    matches = sum(1 for kw in trigger_keywords if kw.lower() in query_lower)
    return matches >= 1


def run_trigger_tests(skill_folder: Path, test_cases: dict) -> dict:
    """トリガーテストを実行して結果を返す"""
    skill_name = test_cases.get("skill_name", skill_folder.name)
    description = parse_skill_description(skill_folder)

    print(f"\n{'='*60}")
    print(f"  🧪 トリガーテスト: {skill_name}")
    print(f"{'='*60}")
    print(f"\n  Description:\n  {description[:120]}...")

    triggering = test_cases.get("triggering_tests", {})
    should_trigger = triggering.get("should_trigger", [])
    should_not_trigger = triggering.get("should_not_trigger", [])

    results = {
        "skill_name": skill_name,
        "total": 0,
        "passed": 0,
        "failed": 0,
        "failures": [],
    }

    # Should Trigger テスト
    print(f"\n  ▶ Should Trigger テスト（{len(should_trigger)}件）")
    for query in should_trigger:
        results["total"] += 1
        triggered = test_trigger_with_api(query, description, skill_name)
        if triggered:
            results["passed"] += 1
            print(f"  ✅  PASS: '{query}'")
        else:
            results["failed"] += 1
            results["failures"].append({"query": query, "expected": "trigger", "actual": "not triggered"})
            print(f"  ❌  FAIL: '{query}' → トリガーされませんでした")

    # Should NOT Trigger テスト
    print(f"\n  ▶ Should NOT Trigger テスト（{len(should_not_trigger)}件）")
    for query in should_not_trigger:
        results["total"] += 1
        triggered = test_trigger_with_api(query, description, skill_name)
        if not triggered:
            results["passed"] += 1
            print(f"  ✅  PASS: '{query}' → 正しくスキップ")
        else:
            results["failed"] += 1
            results["failures"].append({"query": query, "expected": "not trigger", "actual": "triggered"})
            print(f"  ❌  FAIL: '{query}' → 誤ってトリガーされました（オーバートリガー）")

    # サマリー
    trigger_rate = results["passed"] / results["total"] * 100 if results["total"] > 0 else 0
    print(f"\n{'─'*60}")
    print(f"  📊 結果サマリー")
    print(f"     合計: {results['total']}件")
    print(f"     成功: {results['passed']}件")
    print(f"     失敗: {results['failed']}件")
    print(f"     成功率: {trigger_rate:.1f}%")

    if trigger_rate >= 90:
        print(f"  ✅  目標達成（90%以上）")
    elif trigger_rate >= 70:
        print(f"  ⚠️  要改善（目標: 90%以上）")
        print(f"      → description にトリガーフレーズを追加してください")
    else:
        print(f"  ❌  大幅な改善が必要（目標: 90%以上）")
        print(f"      → description の 'Use when' 節を見直してください")

    if results["failures"]:
        print(f"\n  🔧 改善提案:")
        for f in results["failures"]:
            if f["expected"] == "trigger":
                print(f"     → '{f['query']}' をトリガーするフレーズを description に追加")
            else:
                print(f"     → description にネガティブトリガーを追加: 'Do NOT use for ...'")

    print(f"{'─'*60}")
    return results


def main():
    parser = argparse.ArgumentParser(description="スキルのトリガーテストを実行します")
    parser.add_argument("--skill", required=True, help="スキルフォルダのパス")
    parser.add_argument("--test-suite", required=True, help="テストケース JSON のパス")
    args = parser.parse_args()

    skill_path = Path(args.skill).resolve()
    test_path = Path(args.test_suite).resolve()

    if not skill_path.exists():
        print(f"エラー: スキルフォルダが見つかりません: {skill_path}")
        sys.exit(1)
    if not test_path.exists():
        print(f"エラー: テストケースファイルが見つかりません: {test_path}")
        sys.exit(1)

    with open(test_path, encoding="utf-8") as f:
        test_cases = json.load(f)

    results = run_trigger_tests(skill_path, test_cases)
    sys.exit(0 if results["failed"] == 0 else 1)


if __name__ == "__main__":
    main()
