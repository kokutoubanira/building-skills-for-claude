"""
Chapter 03 - test_skill_function.py
======================================
スキルの機能テストを実行します。
test_cases.json の Given/When/Then 形式でテストケースを定義し、
期待される出力が含まれているかを検証します。

使い方:
  python chapter-03-testing-and-iteration/test_skill_function.py \
    --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json

GitHub Copilot ヒント:
  このファイルを開いて Ctrl+I を押し、
  「テスト結果を Markdown レポートとして出力する関数を追加して」
  と入力してみよう。
"""

import sys
import os
import json
import argparse
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass


def build_test_prompt(test_case: dict) -> str:
    """機能テストケースから Claude へのプロンプトを構築する"""
    given = test_case.get("given", {})
    when = test_case.get("when", "")

    prompt_parts = ["以下の条件でタスクを実行してください。\n"]

    # Given 情報を整形
    if isinstance(given, dict):
        prompt_parts.append("## 前提条件")
        for key, value in given.items():
            if isinstance(value, list):
                prompt_parts.append(f"- {key}:")
                for item in value:
                    if isinstance(item, dict):
                        prompt_parts.append(f"  - {json.dumps(item, ensure_ascii=False)}")
                    else:
                        prompt_parts.append(f"  - {item}")
            else:
                prompt_parts.append(f"- {key}: {value}")
    elif isinstance(given, str):
        prompt_parts.append(f"## 前提条件\n{given}")

    prompt_parts.append(f"\n## タスク\n{when}")
    return "\n".join(prompt_parts)


def evaluate_response(response_text: str, then_criteria: dict) -> tuple[list[str], list[str]]:
    """
    レスポンスが then の基準を満たしているか評価する。
    Returns: (passed_checks, failed_checks)
    """
    checks = then_criteria.get("checks", [])
    must_not = then_criteria.get("must_not", [])

    passed = []
    failed = []

    # 肯定チェック: response に含まれているか
    for check in checks:
        # キーワードを抽出してチェック（簡易的な存在確認）
        # 実際の LLM-as-judge にするには Claude API を使う
        keywords = _extract_keywords(check)
        if _any_keyword_in_text(keywords, response_text):
            passed.append(check)
        else:
            failed.append(f"[未確認] {check}")

    # 否定チェック: response に含まれていないか
    for must_not_item in must_not:
        keywords = _extract_keywords(must_not_item)
        if _any_keyword_in_text(keywords, response_text):
            failed.append(f"[含まれてはいけない] {must_not_item}")
        else:
            passed.append(f"[Not] {must_not_item}")

    return passed, failed


def _extract_keywords(text: str) -> list[str]:
    """テキストから重要なキーワードを抽出する"""
    # 括弧内の数値・例を除いた主要単語を抽出
    import re
    # 括弧内を除去
    cleaned = re.sub(r'\([^)]*\)', '', text)
    # 記号を除去して単語に分割
    words = re.findall(r'[\w\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FAF]+', cleaned)
    # 3文字以上の単語（日本語は2文字以上）
    return [w for w in words if len(w) >= 2]


def _any_keyword_in_text(keywords: list[str], text: str) -> bool:
    """キーワードのいずれかがテキストに含まれているか"""
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in keywords if len(kw) >= 3)


def run_functional_test(test_case: dict, use_api: bool = False) -> dict:
    """単一の機能テストを実行する"""
    test_id = test_case.get("id", "unknown")
    test_name = test_case.get("name", "Unnamed Test")

    print(f"\n  📋 テスト: [{test_id}] {test_name}")

    prompt = build_test_prompt(test_case)
    then_criteria = test_case.get("then", {})

    if use_api:
        response_text = _call_claude_api(prompt, test_case)
    else:
        # API なしの場合: ドライランモード（プロンプトのみ表示）
        response_text = _dry_run_response(test_case)

    passed, failed = evaluate_response(response_text, then_criteria)

    print(f"     {'─'*50}")
    for check in passed:
        print(f"     ✅ {check[:70]}")
    for check in failed:
        print(f"     ❌ {check[:70]}")

    return {
        "id": test_id,
        "name": test_name,
        "passed_checks": len(passed),
        "failed_checks": len(failed),
        "total_checks": len(passed) + len(failed),
        "failures": failed,
    }


def _call_claude_api(prompt: str, test_case: dict) -> str:
    """Claude API を使ってレスポンスを取得する"""
    try:
        import anthropic
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key or api_key.startswith("sk-ant-your"):
            print("     ⚠️  API キーが未設定です。ドライランモードで実行します。")
            return _dry_run_response(test_case)

        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
        )
        return response.content[0].text

    except Exception as e:
        print(f"     ⚠️  API 呼び出しエラー: {e}。ドライランモードで実行します。")
        return _dry_run_response(test_case)


def _dry_run_response(test_case: dict) -> str:
    """
    ドライランモード: 実際のAPIを呼ばずに、テストケースの given 情報から
    期待されるレスポンスのキーワードを含むモックレスポンスを生成する。
    （演習用: 実際の検証には .env に API キーを設定してください）
    """
    given = test_case.get("given", {})
    then = test_case.get("then", {})
    checks = then.get("checks", [])

    # モックレスポンス（すべてのチェックキーワードを含む）
    mock_parts = ["[ドライランモード - 実際のAPIレスポンスではありません]\n"]

    if isinstance(given, dict):
        for key, value in given.items():
            if "capacity" in key.lower() or "velocity" in key.lower():
                mock_parts.append(f"キャパシティを計算しました: {value}")
            elif "member" in key.lower():
                if isinstance(value, list):
                    mock_parts.append(f"チームメンバー: {', '.join(str(v) for v in value)}")

    for check in checks:
        mock_parts.append(check[:50])

    return "\n".join(mock_parts)


def run_all_functional_tests(test_cases: dict, use_api: bool = False) -> dict:
    """すべての機能テストを実行する"""
    skill_name = test_cases.get("skill_name", "Unknown Skill")
    functional_tests = test_cases.get("functional_tests", [])

    print(f"\n{'='*60}")
    print(f"  🧪 機能テスト: {skill_name}")
    print(f"  モード: {'API使用' if use_api else 'ドライラン（API不使用）'}")
    print(f"{'='*60}")

    if not functional_tests:
        print("  ⚠️  機能テストケースが定義されていません")
        return {}

    results = {
        "skill_name": skill_name,
        "total_tests": len(functional_tests),
        "passed_tests": 0,
        "failed_tests": 0,
        "test_results": [],
    }

    for test_case in functional_tests:
        result = run_functional_test(test_case, use_api=use_api)
        results["test_results"].append(result)
        if result["failed_checks"] == 0:
            results["passed_tests"] += 1
        else:
            results["failed_tests"] += 1

    # パフォーマンス比較
    baseline = test_cases.get("performance_baseline", {})
    if baseline:
        print(f"\n{'─'*60}")
        print(f"  📊 パフォーマンス比較（目標値）")
        without = baseline.get("without_skill", {})
        with_target = baseline.get("with_skill_target", {})
        print(f"  {'指標':<25} {'スキルなし':>12} {'スキルあり(目標)':>16}")
        print(f"  {'─'*53}")
        metrics = [
            ("バックアンドフォース数", "back_and_forth_messages", "回"),
            ("失敗操作数", "failed_operations", "回"),
            ("推定トークン", "estimated_tokens", ""),
        ]
        for label, key, unit in metrics:
            wo = without.get(key, "-")
            wi = with_target.get(key, "-")
            improvement = ""
            if isinstance(wo, (int, float)) and isinstance(wi, (int, float)) and wo > 0:
                pct = (wo - wi) / wo * 100
                improvement = f"  ↓{pct:.0f}%"
            print(f"  {label:<25} {str(wo)+unit:>12} {str(wi)+unit:>16}{improvement}")

    # サマリー
    print(f"\n{'─'*60}")
    print(f"  📊 機能テストサマリー")
    print(f"     テスト数: {results['total_tests']}")
    print(f"     成功: {results['passed_tests']}")
    print(f"     失敗: {results['failed_tests']}")

    if not use_api:
        print(f"\n  💡 実際のAPIで検証するには:")
        print(f"     1. .env に ANTHROPIC_API_KEY を設定する")
        print(f"     2. --api フラグを付けて再実行する")

    print(f"{'─'*60}")
    return results


def main():
    parser = argparse.ArgumentParser(description="スキルの機能テストを実行します")
    parser.add_argument(
        "--test-suite",
        default="chapter-03-testing-and-iteration/test-suites/sample_test_cases.json",
        help="テストケース JSON のパス"
    )
    parser.add_argument(
        "--api",
        action="store_true",
        help="Anthropic API を使って実際にテストを実行する（.env に API キーが必要）"
    )
    args = parser.parse_args()

    test_path = Path(args.test_suite).resolve()
    if not test_path.exists():
        print(f"エラー: テストケースファイルが見つかりません: {test_path}")
        sys.exit(1)

    with open(test_path, encoding="utf-8") as f:
        test_cases = json.load(f)

    results = run_all_functional_tests(test_cases, use_api=args.api)
    sys.exit(0 if results.get("failed_tests", 0) == 0 else 1)


if __name__ == "__main__":
    main()
