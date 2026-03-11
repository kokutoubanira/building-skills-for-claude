"""
Chapter 05 - troubleshoot.py
==============================
スキルの自動診断ツール。
よくある問題を検出して解決策を提案します。

対応する症状:
  1. スキルがアップロードできない
  2. スキルが自動トリガーされない
  3. スキルが頻繁に誤トリガーされる
  4. 手順が守られない（指示が不明確）
  5. コンテキストが大きすぎる

使い方:
  python chapter-05-patterns-and-troubleshooting/troubleshoot.py --skill <スキルフォルダパス>
  python chapter-05-patterns-and-troubleshooting/troubleshoot.py --skill chapter-04-distribution-and-sharing/sample-skill

GitHub Copilot ヒント:
  このファイルを Ctrl+I で開き、
  「MCP 接続問題の診断チェックを追加して」と入力してみよう。
"""

import sys
import re
import argparse
from pathlib import Path


# ────────────────────────────────────────────────────────────
# 診断チェック
# ────────────────────────────────────────────────────────────

class DiagnosticResult:
    def __init__(self):
        self.issues: list[dict] = []
        self.warnings: list[dict] = []
        self.passed: list[str] = []

    def issue(self, symptom: str, cause: str, solution: str):
        self.issues.append({"symptom": symptom, "cause": cause, "solution": solution})

    def warn(self, msg: str, suggestion: str = ""):
        self.warnings.append({"msg": msg, "suggestion": suggestion})

    def ok(self, msg: str):
        self.passed.append(msg)


def parse_frontmatter(text: str) -> dict:
    """SKILL.md から frontmatter を解析する（簡易版）"""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}

    end_idx = None
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        return {}

    fm = {}
    desc_lines = []
    collecting_desc = False
    indent_thresh = 0

    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped:
            continue

        indent = len(line) - len(line.lstrip())

        if collecting_desc:
            if indent > indent_thresh or indent >= 2:
                desc_lines.append(stripped)
                continue
            else:
                collecting_desc = False
                fm["description"] = " ".join(desc_lines)

        if ":" in stripped and not collecting_desc:
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if val in ("|", ">", "|-", ">-", ""):
                if key == "description":
                    collecting_desc = True
                    indent_thresh = indent
                    desc_lines = []
            else:
                fm[key] = val

    if collecting_desc and desc_lines:
        fm["description"] = " ".join(desc_lines)

    return fm


def check_upload_issues(skill_folder: Path, result: DiagnosticResult):
    """症状1: アップロードできない問題を診断"""

    # SKILL.md の存在と命名
    skill_md = skill_folder / "SKILL.md"
    if not skill_md.exists():
        result.issue(
            symptom="SKILL.md が見つかりません",
            cause="ファイル名が SKILL.md と完全一致していません",
            solution="ファイルを正確に 'SKILL.md' に名前変更してください（大文字・小文字が一致していること）"
        )
        return

    result.ok("SKILL.md が存在する")

    # frontmatter の --- デリミタ
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        result.issue(
            symptom="frontmatter が認識されない",
            cause="SKILL.md が '---' で始まっていません",
            solution="ファイルの先頭に --- を追加してください"
        )
        return

    lines = text.splitlines()
    has_close_delimiter = any(line.strip() == "---" for line in lines[1:20])
    if not has_close_delimiter:
        result.issue(
            symptom="Invalid frontmatter エラー",
            cause="YAML frontmatter の閉じ区切り '---' がありません",
            solution="frontmatter の最後に --- を追加してください"
        )
    else:
        result.ok("frontmatter の --- デリミタが正しい")    # XML タグの検出（frontmatter 部分のみを対象にする）
    # VS Code が挿入する <!-- filepath: ... --> コメント行と YAML ブロックスカラー記号 > は除外
    text_for_check = "\n".join(
        line for line in text.splitlines()
        if not line.strip().startswith("<!--")
    )
    fm_end = text_for_check.find("\n---", 3)  # 2つ目の --- の位置
    frontmatter_text = text_for_check[:fm_end] if fm_end != -1 else text_for_check[:500]
    # <tag> または </tag> 形式の XML タグのみ検出（YAML の > スカラーは除外）
    if re.search(r'<[a-zA-Z/][^>]*>', frontmatter_text):
        result.issue(
            symptom="Invalid frontmatter エラー",
            cause="frontmatter 内に XML タグ（< >）が含まれています",
            solution="< と > を frontmatter から除去してください（セキュリティ制限）"
        )
    else:
        result.ok("XML タグが含まれていない")# フォルダ名（数字始まりも教材用フォルダとして許容）
    if not re.match(r'^[a-z0-9][a-z0-9-]*$', skill_folder.name):
        result.issue(
            symptom="Invalid skill name エラー",
            cause=f"フォルダ名にスペース・大文字・アンダースコアが含まれています: '{skill_folder.name}'",
            solution="フォルダ名を kebab-case に変更してください（例: my-skill-name）"
        )
    else:
        result.ok(f"フォルダ名が kebab-case: '{skill_folder.name}'")

    # README.md の有無
    if (skill_folder / "README.md").exists():
        result.issue(
            symptom="アップロード後にスキルが正しく動作しない",
            cause="スキルフォルダ内に README.md が含まれています",
            solution="README.md をスキルフォルダから削除してください（SKILL.md に統合）"
        )
    else:
        result.ok("README.md がスキルフォルダ内に存在しない")


def check_triggering_issues(skill_folder: Path, result: DiagnosticResult):
    """症状2・3: トリガー問題を診断"""

    skill_md = skill_folder / "SKILL.md"
    if not skill_md.exists():
        return

    text = skill_md.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)
    description = fm.get("description", "")

    if not description:
        result.issue(
            symptom="スキルが自動トリガーされない",
            cause="description フィールドがありません",
            solution="frontmatter に description フィールドを追加してください"
        )
        return

    # description の長さチェック
    if len(description) > 1024:
        result.issue(
            symptom="frontmatter エラー",
            cause=f"description が 1024 文字を超えています（{len(description)} 文字）",
            solution="description を 1024 文字以内に短縮してください"
        )
    else:
        result.ok(f"description の長さが適切: {len(description)} 文字")

    # トリガーフレーズの確認
    trigger_markers = ["use when", "when user", "use for", "trigger"]
    has_trigger = any(m in description.lower() for m in trigger_markers)
    if not has_trigger:
        result.issue(
            symptom="スキルが自動トリガーされない",
            cause="description にトリガー条件（'Use when...'）が含まれていません",
            solution=(
                "description に以下を追加してください:\n"
                "         Use when user says '[フレーズ1]', '[フレーズ2]', or asks to '[動詞+目的語]'."
            )
        )
    else:
        result.ok("description にトリガー条件が含まれている")

    # description の具体性チェック（汎用すぎる表現の検出）
    vague_patterns = ["helps with", "handles", "does things", "manages stuff", "general"]
    vague_found = [p for p in vague_patterns if p in description.lower()]
    if vague_found:
        result.warn(
            f"description に汎用的すぎる表現があります: {vague_found}",
            "より具体的なユースケースと動詞を使ってください"
        )

    # ネガティブトリガーの確認（オーバートリガー防止）
    if "do not" in description.lower() or "not use" in description.lower():
        result.ok("ネガティブトリガーが設定されている")
    else:
        result.warn(
            "ネガティブトリガーが設定されていません",
            "オーバートリガーが発生する場合は 'Do NOT use for ...' を追加してください"
        )


def check_instruction_quality(skill_folder: Path, result: DiagnosticResult):
    """症状4: 手順が守られない問題を診断"""

    skill_md = skill_folder / "SKILL.md"
    if not skill_md.exists():
        return

    text = skill_md.read_text(encoding="utf-8")

    # 本文の長さ
    # frontmatter を除いた本文
    lines = text.splitlines()
    body_start = 0
    delimiter_count = 0
    for i, line in enumerate(lines):
        if line.strip() == "---":
            delimiter_count += 1
            if delimiter_count == 2:
                body_start = i + 1
                break
    body = "\n".join(lines[body_start:])

    body_word_count = len(body.split())

    if body_word_count < 50:
        result.issue(
            symptom="手順が守られない",
            cause="SKILL.md の本文が非常に短く、手順が不十分です",
            solution="具体的な手順・例・トラブルシューティングを追加してください"
        )
    elif body_word_count > 3000:
        result.warn(
            f"SKILL.md の本文が大きいです（{body_word_count} 語）",
            "5,000 語を目安に、詳細ドキュメントは references/ フォルダに移動してください"
        )
    else:
        result.ok(f"SKILL.md の本文サイズが適切: {body_word_count} 語")

    # 具体的な手順の確認（ステップ形式 or 番号付きリスト）
    has_steps = bool(
        re.search(r'## Step \d+', text, re.IGNORECASE) or
        re.search(r'### Step \d+', text, re.IGNORECASE) or
        re.search(r'\d+\. .{10,}', text)
    )
    if not has_steps:
        result.warn(
            "明示的なステップ構造が見当たりません",
            "'## Step 1: ...' の形式で手順を明確に番号付けしてください"
        )
    else:
        result.ok("ステップ構造が存在する")

    # 例（Examples）セクションの確認
    has_examples = "## Example" in text or "## examples" in text.lower()
    if not has_examples:
        result.warn(
            "Examples セクションがありません",
            "'## Examples' セクションを追加して典型的なユースケースを示してください"
        )
    else:
        result.ok("Examples セクションが存在する")

    # エラーハンドリングの確認
    has_error_handling = any(
        kw in text.lower()
        for kw in ["troubleshoot", "error", "エラー", "problem", "issue", "failed"]
    )
    if not has_error_handling:
        result.warn(
            "エラーハンドリングの記述が見当たりません",
            "'## Troubleshooting' セクションでよくあるエラーと解決策を記述してください"
        )
    else:
        result.ok("エラーハンドリングの記述が存在する")


def check_context_size(skill_folder: Path, result: DiagnosticResult):
    """症状5: コンテキストサイズの問題を診断"""

    total_size = 0
    file_sizes = []

    for f in skill_folder.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".txt", ".py", ".sh", ".json"):
            size = f.stat().st_size
            total_size += size
            file_sizes.append((f.relative_to(skill_folder), size))

    skill_md_size = 0
    skill_md = skill_folder / "SKILL.md"
    if skill_md.exists():
        skill_md_size = skill_md.stat().st_size
        # SKILL.md の語数（5,000 語目安）
        content = skill_md.read_text(encoding="utf-8")
        words = len(content.split())
        if words > 5000:
            result.issue(
                symptom="レスポンスが遅い・品質が低下している",
                cause=f"SKILL.md が大きすぎます（{words} 語）",
                solution=(
                    "詳細なドキュメントを references/ フォルダに移動してください。\n"
                    "         SKILL.md からは 'references/api-guide.md を参照すること' と記載するだけにしてください"
                )
            )
        elif words > 2000:
            result.warn(
                f"SKILL.md がやや大きいです（{words} 語）",
                "references/ への分割を検討してください（目安: 5,000 語以下）"
            )
        else:
            result.ok(f"SKILL.md のサイズが適切: {words} 語")

    # 総ファイルサイズ
    total_kb = total_size / 1024
    if total_kb > 500:
        result.warn(
            f"スキル全体のサイズが大きいです: {total_kb:.0f} KB",
            "不要なファイルを削除するか、大きいファイルを外部リンクで参照してください"
        )
    else:
        result.ok(f"スキル全体のサイズが適切: {total_kb:.0f} KB")


# ────────────────────────────────────────────────────────────
# メイン診断
# ────────────────────────────────────────────────────────────

def run_diagnostics(skill_folder: Path) -> DiagnosticResult:
    """すべての診断を実行する"""
    result = DiagnosticResult()

    check_upload_issues(skill_folder, result)
    check_triggering_issues(skill_folder, result)
    check_instruction_quality(skill_folder, result)
    check_context_size(skill_folder, result)

    return result


def print_report(skill_folder: Path, result: DiagnosticResult):
    """診断レポートを表示する"""
    print(f"\n{'='*64}")
    print(f"  🔧 スキル自動診断レポート")
    print(f"  対象: {skill_folder.name}")
    print(f"{'='*64}")

    if result.passed:
        print(f"\n  ✅ 正常 ({len(result.passed)}件)")
        for msg in result.passed:
            print(f"     ✅ {msg}")

    if result.warnings:
        print(f"\n  ⚠️  警告 ({len(result.warnings)}件)")
        for w in result.warnings:
            print(f"     ⚠️  {w['msg']}")
            if w["suggestion"]:
                print(f"        💡 {w['suggestion']}")

    if result.issues:
        print(f"\n  ❌ 問題が検出されました ({len(result.issues)}件)")
        for i, issue in enumerate(result.issues, 1):
            print(f"\n     [{i}] 症状: {issue['symptom']}")
            print(f"         原因: {issue['cause']}")
            print(f"         解決: {issue['solution']}")

    print(f"\n{'─'*64}")
    total = len(result.issues) + len(result.warnings) + len(result.passed)
    if not result.issues and not result.warnings:
        print(f"  ✅  問題なし！スキルは正しく設定されています。")
    elif not result.issues:
        print(f"  ⚠️  重大な問題はありません。{len(result.warnings)}件の改善点があります。")
    else:
        print(f"  ❌  {len(result.issues)}件の問題を修正してください。")
        print(f"      修正後に validate_skill.py で再確認してください。")

    print()
    print(f"  📖 詳細: The Complete Guide to Building Skills for Claude")
    print(f"     Chapter 5: Patterns and Troubleshooting")
    print(f"{'─'*64}")


def main():
    parser = argparse.ArgumentParser(description="スキルの自動診断ツール")
    parser.add_argument("--skill", required=True, help="スキルフォルダのパス")
    args = parser.parse_args()

    skill_folder = Path(args.skill).resolve()

    if not skill_folder.exists():
        print(f"エラー: フォルダが見つかりません: {skill_folder}")
        sys.exit(1)

    result = run_diagnostics(skill_folder)
    print_report(skill_folder, result)

    sys.exit(0 if not result.issues else 1)


if __name__ == "__main__":
    main()
