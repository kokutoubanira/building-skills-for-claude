---
name: report-generator
description: >
  Generates high-quality reports through iterative refinement with
  automated quality checks. Use when user says "create report",
  "generate report", "write analysis report", "make data report",
  or "create business report".
license: MIT
metadata:
  author: handson-sample
  version: 1.0.0
  category: document-creation
---

# Report Generator

## Overview

**Pattern: Iterative Refinement**

初期ドラフトを生成し、品質チェックスクリプトで問題を検出して、  
品質閾値を満たすまで自動的に改善を繰り返します。  
最大 3 回のリファインメントループを実行します。

---

## Step 1: Initial Draft Generation

ユーザーからデータや要件を受け取り、初期ドラフトを生成すること：

1. 必要情報を確認（対象読者・期間・含めるべきデータ）
2. 適切なレポート構造を選択
3. 初期ドラフトをファイルに保存

```
python scripts/save_draft.py --content "{draft_content}" --output "draft_v1.md"
```

---

## Step 2: Quality Check

品質チェックスクリプトを実行すること：

```
python scripts/check_report.py --input draft_v1.md
```

スクリプトが以下を確認する：
- 必須セクションの存在（Executive Summary, Data, Conclusion）
- 数値に単位が付いているか
- 見出しレベルの一貫性
- 文字数（最低 300 文字）

期待される出力:
```json
{
  "score": 85,
  "issues": [
    {"type": "missing_section", "detail": "Executive Summary がありません"},
    {"type": "no_units", "lines": [12, 34]}
  ]
}
```

---

## Refinement Loop

**品質スコアが 90 未満の場合**、以下を繰り返すこと（最大 3 回）：

1. スクリプトが報告した各 issue を確認する
2. 対象箇所を修正する
3. バージョン番号を上げてファイルに保存（draft_v2.md, draft_v3.md...）
4. 品質チェックを再実行する

```
python scripts/check_report.py --input draft_v{N}.md
```

---

## Step 3: Finalization

品質スコア 90 以上、またはリファインメント 3 回到達で最終化すること：

1. 最終フォーマットを適用
2. 最終ファイルとして保存

```
python scripts/finalize_report.py --input draft_v{N}.md --output final_report.md
```

3. サマリーを出力:
```
✅ レポート生成完了（品質スコア: {score}/100）
- リファインメント回数: {N} 回
- 最終ファイル: final_report.md
- 修正した問題: {issue_count} 件
```

---

## When to Stop Iterating

3 回のループ後も品質スコアが低い場合は、ユーザーに状況を報告する：

```
⚠️ 品質スコアが目標値（90）に達しませんでした（現在: {score}）
以下の問題が残っています：
- {issue1}
- {issue2}

手動で修正するか、追加情報を提供してください。
```

---

## Examples

### Example 1: 週次営業レポート

**User says:** "先週の売上データからレポートを作って"

**Actions:**
1. データを受け取って初期ドラフト生成
2. 品質チェック → スコア 72（Executive Summary なし）
3. Executive Summary を追加 → スコア 88（数値に単位なし）
4. 単位を追加 → スコア 95 → 最終化

**Result:** final_report.md（スコア 95/100）
