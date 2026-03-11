"""
doc-asset-creation/scripts/generate_report.py
================================================
SKILL.md の指示に従ってレポートのテンプレートを生成するスクリプト。
Claude が `scripts/generate_report.py` を呼び出したときに使用される。

使い方（Claude が実行する想定）:
  python scripts/generate_report.py \
    --type weekly \
    --period "2026-W11" \
    --output report.md

直接実行:
  python chapter-02-planning-and-design/skill-templates/doc-asset-creation/scripts/generate_report.py \
    --type weekly --period "2026-W11"
"""

import argparse
import json
from datetime import datetime, date, timedelta
from pathlib import Path


# ──────────────────────────────────────────────
# テンプレート定義
# ──────────────────────────────────────────────

TEMPLATES = {
    "weekly": """\
# 週次レポート: {period}

> 生成日: {generated_at}

---

## 📊 今週のサマリー

[3〜5文で主要な成果・状況を記述してください]

---

## ✅ 完了タスク

| タスク名 | 担当者 | 完了日 | 成果 |
|---------|--------|--------|------|
| （例）認証機能の修正 | 田中 | {example_date} | バグ解消・テスト3件追加 |

---

## 🔄 進行中タスク

| タスク名 | 担当者 | 進捗 | 次のアクション |
|---------|--------|------|----------------|
| （例）ダッシュボード開発 | 鈴木 | 60% | UI レビュー待ち |

---

## ⚠️ 課題・リスク

| 課題 | 影響度 | 対応策 |
|------|--------|--------|
| （例）外部 API のレート制限 | 中 | キャッシュ実装で対処予定 |

---

## 📅 来週の計画

- [ ] （例）ダッシュボード: レビュー対応・マージ
- [ ] （例）パフォーマンス計測: ベースライン測定開始

---

*このレポートは `doc-report-generator` スキルによって生成されました*
""",
    "spec": """\
# 仕様書: {title}

> バージョン: 1.0.0 | 生成日: {generated_at} | ステータス: Draft

---

## 1. 概要

**目的**: [このシステム・機能が解決する問題を1〜3文で記述]

**スコープ**: [対象範囲と対象外の範囲を明記]

---

## 2. 要件

### 機能要件

| ID | 要件 | 優先度 | 受入条件 |
|----|------|--------|----------|
| FR-001 | [要件名] | Must Have | [テスト可能な条件] |
| FR-002 | [要件名] | Should Have | [テスト可能な条件] |

### 非機能要件

| 項目 | 目標値 |
|------|--------|
| レスポンスタイム | 95パーセンタイルで 500ms 以下 |
| 可用性 | 99.9%（月次ダウンタイム 43分以下） |
| 同時接続数 | 1,000 ユーザー |

---

## 3. 設計

[アーキテクチャ図・コンポーネント説明]

---

## 4. インターフェース

[API エンドポイント・UI コンポーネント・外部システム連携]

---

## 5. テスト計画

[テストケース・受入基準・パフォーマンステスト]

---

## 6. 変更履歴

| バージョン | 日付 | 変更内容 | 担当者 |
|-----------|------|----------|--------|
| 1.0.0 | {generated_at} | 初版作成 | — |
""",
    "minutes": """\
# 議事録: {title}

> 日時: {period} | 生成日: {generated_at}

---

## 参加者

| 氏名 | 役割 | 出欠 |
|------|------|------|
| （例）田中 太郎 | ファシリテーター | ✅ 出席 |
| （例）鈴木 花子 | 書記 | ✅ 出席 |

---

## アジェンダと議論内容

### 1. [アジェンダ項目1]

**議論:**
[議論の内容を要約]

**決定事項:**
- [決定した内容]

---

### 2. [アジェンダ項目2]

**議論:**
[議論の内容を要約]

**決定事項:**
- [決定した内容]

---

## アクションアイテム

| # | アクション | 担当者 | 期限 | ステータス |
|---|-----------|--------|------|-----------|
| 1 | [具体的なアクション] | [担当者名] | [期日] | 未着手 |
| 2 | [具体的なアクション] | [担当者名] | [期日] | 未着手 |

---

## 次回ミーティング

- **日時**: [次回日時]
- **場所/URL**: [場所またはオンライン URL]
- **アジェンダ（案）**: [次回の予定議題]

---

*この議事録は `doc-report-generator` スキルによって生成されました*
""",
}


# ──────────────────────────────────────────────
# メイン処理
# ──────────────────────────────────────────────

def generate(report_type: str, period: str, title: str, output: str | None) -> None:
    template = TEMPLATES.get(report_type)
    if template is None:
        available = ", ".join(TEMPLATES.keys())
        raise ValueError(f"不明なレポート種類: '{report_type}'. 使用可能: {available}")

    today = date.today().strftime("%Y-%m-%d")
    example_date = (date.today() - timedelta(days=2)).strftime("%Y-%m-%d")

    content = template.format(
        period=period or today,
        title=title or "（タイトル未設定）",
        generated_at=today,
        example_date=example_date,
    )

    if output:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print(f"✅ レポートを生成しました: {out_path}")
        print(f"   種類: {report_type}")
        print(f"   期間: {period or today}")
        print(f"   文字数: {len(content):,}")
    else:
        print(content)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="スタイルガイドに従ったレポートテンプレートを生成します",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 週次レポートを標準出力に表示
  python generate_report.py --type weekly --period "2026-W11"

  # 仕様書をファイルに保存
  python generate_report.py --type spec --title "決済システムリニューアル" --output spec.md

  # 議事録を生成
  python generate_report.py --type minutes --title "週次定例 2026-03-11" --period "2026-03-11 14:00"
        """,
    )
    parser.add_argument(
        "--type",
        choices=list(TEMPLATES.keys()),
        default="weekly",
        help=f"レポート種類（デフォルト: weekly）",
    )
    parser.add_argument("--period", default="", help="レポート対象期間（例: 2026-W11）")
    parser.add_argument("--title", default="", help="レポートタイトル（spec/minutes 用）")
    parser.add_argument("--output", default=None, help="出力ファイルパス（省略時は標準出力）")

    args = parser.parse_args()
    generate(args.type, args.period, args.title, args.output)


if __name__ == "__main__":
    main()
