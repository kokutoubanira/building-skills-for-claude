"""
Chapter 01 - validate_skill.py
================================
Skills フォルダの構造・frontmatter が技術要件を満たしているか検証します。

使い方:
  python chapter-01-fundamentals/validate_skill.py <スキルフォルダのパス>

例:
  python chapter-01-fundamentals/validate_skill.py chapter-01-fundamentals/my-first-skill
  python chapter-01-fundamentals/validate_skill.py chapter-02-planning-and-design/skill-templates/doc-asset-creation

GitHub Copilot ヒント:
  このファイルを開いて Ctrl+I を押し、
  「YAML の allowed-tools フィールドの検証も追加して」と入力してみよう。
"""

import sys
import os
import re
from pathlib import Path


# ────────────────────────────────────────────────────────────
# YAML frontmatter パーサー（外部ライブラリ不要）
# ────────────────────────────────────────────────────────────

def parse_frontmatter(skill_md_text: str) -> tuple[dict, str]:
    """
    SKILL.md のテキストから YAML frontmatter と本文を分離して返す。
    Returns: (frontmatter_dict, body_text)
    """
    lines = skill_md_text.splitlines()

    if not lines or lines[0].strip() != "---":
        return {}, skill_md_text

    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        return {}, skill_md_text

    frontmatter_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1:])    # シンプルな key: value パース（ネスト・ブロックスカラー対応）
    result = {}
    current_key = None
    block_scalar = False   # | または > で始まるブロックスカラー収集中か
    block_lines: list[str] = []
    nested: dict = {}

    def flush_block():
        nonlocal block_scalar, block_lines, current_key
        if block_scalar and current_key and block_lines:
            result[current_key] = " ".join(block_lines).strip()
        block_scalar = False
        block_lines = []

    for line in frontmatter_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(line) - len(line.lstrip())

        # ブロックスカラー収集中の継続行
        if block_scalar and indent > 0:
            block_lines.append(stripped)
            continue

        flush_block()

        if ":" in stripped:
            key, _, value = stripped.partition(":")
            key = key.strip()
            value_raw = value.strip()
            value = value_raw.strip('"').strip("'")

            if indent == 0:
                if nested and current_key and not result.get(current_key):
                    result[current_key] = nested
                    nested = {}
                current_key = key
                if value_raw in ("|", ">", "|-", ">-"):
                    # ブロックスカラー開始
                    block_scalar = True
                    block_lines = []
                elif value:
                    result[key] = value
                    block_scalar = False
                else:
                    nested = {}
            else:
                if current_key and not result.get(current_key):
                    nested[key] = value

    flush_block()
    if nested and current_key and not result.get(current_key):
        result[current_key] = nested

    return result, body


# ────────────────────────────────────────────────────────────
# 検証ルール
# ────────────────────────────────────────────────────────────

class ValidationResult:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passed: list[str] = []

    def error(self, msg: str):
        self.errors.append(f"  ❌  ERROR  : {msg}")

    def warn(self, msg: str):
        self.warnings.append(f"  ⚠️  WARNING: {msg}")

    def ok(self, msg: str):
        self.passed.append(f"  ✅  PASS   : {msg}")

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def validate_folder_name(folder_path: Path, result: ValidationResult):
    """フォルダ名の検証"""
    name = folder_path.name
    # 数字始まり（例: 01-sequential-workflow）も教材用フォルダとして許容
    if re.match(r'^[a-z0-9][a-z0-9-]*$', name):
        result.ok(f"フォルダ名が kebab-case: '{name}'")
    else:
        result.error(
            f"フォルダ名が kebab-case ではありません: '{name}'\n"
            f"         例: 'my-cool-skill' (スペース・大文字・アンダースコア不可)"
        )

    if "claude" in name.lower() or "anthropic" in name.lower():
        result.error(f"フォルダ名に 'claude' または 'anthropic' は使用できません: '{name}'")


def validate_skill_md_exists(folder_path: Path, result: ValidationResult) -> Path | None:
    """SKILL.md の存在確認"""
    skill_md = folder_path / "SKILL.md"

    # 大文字・小文字の揺れを検出
    for f in folder_path.iterdir():
        if f.name.lower() == "skill.md" and f.name != "SKILL.md":
            result.error(f"ファイル名が正確ではありません: '{f.name}' → 'SKILL.md' に変更してください")
            return None

    if skill_md.exists():
        result.ok("SKILL.md が存在する")
        return skill_md
    else:
        result.error("SKILL.md が存在しません（必須ファイル）")
        return None


def validate_no_readme(folder_path: Path, result: ValidationResult):
    """README.md がスキルフォルダ内に存在しないことを確認"""
    if (folder_path / "README.md").exists():
        result.error(
            "README.md はスキルフォルダ内に置いてはいけません。\n"
            "         ドキュメントは SKILL.md または references/ に記述してください。"
        )
    else:
        result.ok("README.md がスキルフォルダ内に存在しない")


def validate_frontmatter(skill_md_path: Path, result: ValidationResult):
    """YAML frontmatter の検証"""
    text = skill_md_path.read_text(encoding="utf-8")

    # デリミタの確認
    if not text.startswith("---"):
        result.error("YAML frontmatter が '---' で始まっていません")
        return

    fm, body = parse_frontmatter(text)

    if not fm:
        result.error("YAML frontmatter を解析できませんでした。'---' デリミタを確認してください")
        return

    result.ok("YAML frontmatter の --- デリミタが正しい")

    # name フィールドの検証
    name = fm.get("name", "")
    if not name:
        result.error("frontmatter に 'name' フィールドがありません")
    elif re.match(r'^[a-z][a-z0-9-]*$', name):
        result.ok(f"name フィールドが kebab-case: '{name}'")
    else:
        result.error(
            f"name フィールドが kebab-case ではありません: '{name}'\n"
            f"         スペース・大文字・アンダースコアは使用できません"
        )

    if "claude" in name.lower() or "anthropic" in name.lower():
        result.error(f"name に 'claude' または 'anthropic' は使用できません: '{name}'")

    # description フィールドの検証
    desc = fm.get("description", "")
    if not desc:
        result.error("frontmatter に 'description' フィールドがありません")
    else:
        if len(desc) > 1024:
            result.error(f"description が 1024 文字を超えています: {len(desc)} 文字")
        else:
            result.ok(f"description の長さが適切: {len(desc)} 文字")

        # XML タグの検出
        if "<" in desc or ">" in desc:
            result.error("description に XML タグ（< >）が含まれています（セキュリティ制限）")
        else:
            result.ok("description に XML タグが含まれていない")

        # トリガーフレーズの確認
        trigger_keywords = ["use when", "when user", "for ", "trigger"]
        has_trigger = any(kw in desc.lower() for kw in trigger_keywords)
        if has_trigger:
            result.ok("description にトリガー条件が含まれている")
        else:
            result.warn(
                "description にトリガー条件（'Use when user asks...' など）が\n"
                "         見つかりません。スキルが自動トリガーされにくい可能性があります"
            )

        # プレースホルダーの検出
        if "[ここに" in desc or "[トリガー" in desc or "ここに" in desc:
            result.warn("description にプレースホルダーが残っています。実際の内容に書き換えてください")

    # SKILL.md 本文の確認
    if len(body.strip()) < 50:
        result.warn("SKILL.md の本文が非常に短いです。手順・例・トラブルシューティングを追加してください")
    else:
        result.ok(f"SKILL.md の本文が存在する: {len(body.strip())} 文字")


def validate_optional_structure(folder_path: Path, result: ValidationResult):
    """オプションフォルダ（scripts/ references/ assets/）の検証"""
    for optional_dir in ["scripts", "references", "assets"]:
        dir_path = folder_path / optional_dir
        if dir_path.exists():
            files = list(dir_path.iterdir())
            result.ok(f"{optional_dir}/ フォルダが存在: {len(files)} ファイル")


# ────────────────────────────────────────────────────────────
# メイン実行
# ────────────────────────────────────────────────────────────

def validate_skill(skill_folder: str) -> bool:
    folder_path = Path(skill_folder).resolve()

    print("\n" + "=" * 60)
    print(f"  🔍 Skills 構造バリデーション")
    print(f"  対象: {folder_path}")
    print("=" * 60)

    if not folder_path.exists():
        print(f"\n  ❌ フォルダが見つかりません: {folder_path}")
        return False

    if not folder_path.is_dir():
        print(f"\n  ❌ 指定されたパスはフォルダではありません: {folder_path}")
        return False

    result = ValidationResult()

    # 各ルールを実行
    validate_folder_name(folder_path, result)
    validate_no_readme(folder_path, result)
    skill_md_path = validate_skill_md_exists(folder_path, result)

    if skill_md_path:
        validate_frontmatter(skill_md_path, result)

    validate_optional_structure(folder_path, result)

    # 結果の表示
    print()
    for msg in result.passed:
        print(msg)
    for msg in result.warnings:
        print(msg)
    for msg in result.errors:
        print(msg)

    print()
    print("─" * 60)
    if result.is_valid:
        if result.warnings:
            print(f"  ⚠️  検証完了（{len(result.warnings)} 件の警告あり）")
        else:
            print(f"  ✅  すべての検証をパスしました！")
        print()
        print("  次のステップ:")
        print("  1. Claude.ai > Settings > Capabilities > Skills で ZIP をアップロード")
        print("  2. スキルをトリガーするフレーズで Claude に話しかけてみましょう")
    else:
        print(f"  ❌  {len(result.errors)} 件のエラーがあります。修正してから再実行してください。")
    print("─" * 60)

    return result.is_valid


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使い方: python validate_skill.py <スキルフォルダのパス>")
        print("例:     python chapter-01-fundamentals/validate_skill.py chapter-01-fundamentals/my-first-skill")
        sys.exit(1)

    success = validate_skill(sys.argv[1])
    sys.exit(0 if success else 1)
