"""
Chapter 04 - package_skill.py
================================
スキルフォルダを Claude.ai にアップロード可能な ZIP ファイルとしてパッケージ化します。

使い方:
  python chapter-04-distribution-and-sharing/package_skill.py <スキルフォルダパス>

例:
  python chapter-04-distribution-and-sharing/package_skill.py chapter-02-planning-and-design/skill-templates/workflow-automation

出力:
  dist/<スキル名>.zip

GitHub Copilot ヒント:
  このファイルを開いて Ctrl+I を押し、
  「複数のスキルフォルダをまとめて ZIP 化するバッチ処理を追加して」
  と入力してみよう。
"""

import sys
import os
import zipfile
import shutil
from pathlib import Path


# ZIP に含めないファイル・フォルダのパターン
EXCLUDE_PATTERNS = {
    "__pycache__",
    ".git",
    ".gitignore",
    ".DS_Store",
    "Thumbs.db",
    "*.pyc",
    "*.pyo",
    ".env",
    "node_modules",
    ".venv",
    "venv",
    "README.md",       # スキルフォルダ内の README.md は除外（ルールに従い）
}


def should_exclude(path: Path, skill_root: Path) -> bool:
    """このパスを ZIP から除外すべきかどうかを判定する"""
    name = path.name

    # 完全一致
    if name in EXCLUDE_PATTERNS:
        return True

    # 拡張子マッチ
    for pattern in EXCLUDE_PATTERNS:
        if pattern.startswith("*.") and name.endswith(pattern[1:]):
            return True

    # README.md はスキルルート直下のみ除外
    if name == "README.md" and path.parent == skill_root:
        return True

    return False


def validate_before_package(skill_folder: Path) -> list[str]:
    """パッケージ化前の簡易バリデーション。エラーリストを返す。"""
    errors = []

    # SKILL.md の存在確認
    if not (skill_folder / "SKILL.md").exists():
        errors.append("SKILL.md が見つかりません（必須ファイル）")

    # フォルダ名の確認
    import re
    if not re.match(r'^[a-z][a-z0-9-]*$', skill_folder.name):
        errors.append(f"フォルダ名が kebab-case ではありません: '{skill_folder.name}'")

    return errors


def create_skill_zip(skill_folder: Path, output_dir: Path) -> Path:
    """
    スキルフォルダを ZIP 化して output_dir に保存する。
    Returns: 生成された ZIP ファイルのパス
    """
    skill_name = skill_folder.name
    zip_path = output_dir / f"{skill_name}.zip"

    print(f"\n{'='*60}")
    print(f"  📦 スキルをパッケージ化しています...")
    print(f"  入力: {skill_folder}")
    print(f"  出力: {zip_path}")
    print(f"{'='*60}")

    # バリデーション
    errors = validate_before_package(skill_folder)
    if errors:
        print("\n  ❌ バリデーションエラー:")
        for e in errors:
            print(f"     - {e}")
        raise ValueError("バリデーションエラーがあります。修正してから再実行してください。")

    # 出力ディレクトリ作成
    output_dir.mkdir(parents=True, exist_ok=True)

    # 既存 ZIP の削除
    if zip_path.exists():
        zip_path.unlink()
        print(f"  ⚠️  既存の ZIP を上書きします: {zip_path.name}")

    # ZIP 作成
    file_count = 0
    excluded_count = 0

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(skill_folder.rglob("*")):
            if file_path.is_dir():
                continue

            # 除外判定（パスのいずれかの部分がパターンに一致するか）
            relative = file_path.relative_to(skill_folder)
            parts = relative.parts

            excluded = any(
                should_exclude(Path(part), skill_folder)
                for part in parts
            ) or should_exclude(file_path, skill_folder)

            if excluded:
                print(f"  ⏭️  スキップ: {relative}")
                excluded_count += 1
                continue

            # ZIP 内のパス: <スキル名>/<相対パス>
            arcname = Path(skill_name) / relative
            zf.write(file_path, arcname)
            print(f"  ✅  追加: {arcname}")
            file_count += 1

    # 結果表示
    zip_size = zip_path.stat().st_size
    print(f"\n{'─'*60}")
    print(f"  📊 パッケージ結果")
    print(f"     含まれるファイル: {file_count} 個")
    print(f"     スキップしたファイル: {excluded_count} 個")
    print(f"     ZIP サイズ: {zip_size:,} bytes ({zip_size/1024:.1f} KB)")
    print(f"     出力先: {zip_path}")
    print(f"{'─'*60}")
    print(f"\n  🚀 Claude.ai へのアップロード手順:")
    print(f"     1. Claude.ai を開く")
    print(f"     2. Settings > Capabilities > Skills に移動")
    print(f"     3. 'Upload Skill' をクリック")
    print(f"     4. {zip_path.name} を選択")
    print(f"     5. スキルを有効化する")
    print(f"     6. Claude に話しかけてテスト:")
    print(f"        → description の 'Use when' 節に記載したフレーズを試す")

    return zip_path


def verify_zip_contents(zip_path: Path) -> None:
    """ZIP の内容を検証して表示する"""
    print(f"\n  🔍 ZIP 内容の確認: {zip_path.name}")
    print(f"  {'─'*40}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()

        has_skill_md = any(n.endswith("SKILL.md") for n in names)
        has_readme = any(n.endswith("README.md") for n in names)

        for name in names:
            print(f"    {name}")

        print()
        if has_skill_md:
            print(f"  ✅  SKILL.md が含まれている")
        else:
            print(f"  ❌  SKILL.md が含まれていません！")

        if has_readme:
            print(f"  ⚠️  README.md が含まれています（スキルフォルダ内に置いてはいけません）")
        else:
            print(f"  ✅  README.md は含まれていない（正しい）")


def main():
    if len(sys.argv) < 2:
        print("使い方: python package_skill.py <スキルフォルダパス>")
        print("例:     python chapter-04-distribution-and-sharing/package_skill.py chapter-02-planning-and-design/skill-templates/workflow-automation")
        sys.exit(1)

    skill_folder = Path(sys.argv[1]).resolve()
    output_dir = Path("dist").resolve()

    if not skill_folder.exists():
        print(f"エラー: フォルダが見つかりません: {skill_folder}")
        sys.exit(1)

    try:
        zip_path = create_skill_zip(skill_folder, output_dir)
        verify_zip_contents(zip_path)
        print(f"\n  ✅  パッケージ化完了！")
    except ValueError as e:
        print(f"\n  ❌  エラー: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
