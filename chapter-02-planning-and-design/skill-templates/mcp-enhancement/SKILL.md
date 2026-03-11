---
name: github-issue-triage
description: >
  Triages and manages GitHub issues using GitHub MCP, applying consistent
  labels, priority, and assignments. Use when user says "triage issues",
  "label this issue", "assign issues", "review open issues", or
  "organize GitHub issues".
license: MIT
metadata:
  author: handson-participant
  version: 1.0.0
  mcp-server: github
  category: mcp-enhancement
---

# GitHub Issue Triage

<!-- TODO: GitHub Copilot ヒント
     references/label-guide.md を参照するセクションを追加してみよう。
     Ctrl+I で「references/label-guide.md を参照するよう指示を追加して」
-->

## Overview

GitHub MCP を使って Issue のトリアージを自動化するスキルです。
ラベル付け・優先度設定・担当者割り当てを一貫したルールで実行します。

---

## Prerequisites

このスキルを使用する前に：
- GitHub MCP サーバーが接続されていること（Settings > Extensions > GitHub）
- リポジトリへの write 権限があること

MCP 接続を確認する：
```
GitHub MCP で [owner]/[repo] のオープンイシュー一覧を取得して
```

---

## Step 1: Fetch Open Issues

GitHub MCP ツールを使ってオープンイシューを取得すること：

```
MCP tool: list_issues
Parameters:
  - owner: [リポジトリオーナー]
  - repo: [リポジトリ名]
  - state: "open"
  - per_page: 50
```

取得後、以下の情報を確認：
- タイトルと本文
- 作成日時
- 既存のラベル
- コメント数

---

## Step 2: Classify Each Issue

各イシューを以下の基準で分類すること：

### Type ラベル（種別）

| ラベル | 基準 |
|--------|------|
| `bug` | 現在動作しているものが壊れている |
| `feature` | 新しい機能の要求 |
| `question` | 使い方の質問 |
| `documentation` | ドキュメントの不備・改善 |
| `maintenance` | 技術的負債・リファクタリング |

### Priority ラベル（優先度）

| ラベル | 基準 |
|--------|------|
| `priority: critical` | 本番環境に影響・即時対応が必要 |
| `priority: high` | 重要機能に影響・今スプリントで対応 |
| `priority: medium` | 影響はあるが回避策がある |
| `priority: low` | 軽微・時間があれば対応 |

詳細なラベルガイドは `references/label-guide.md` を参照すること。

---

## Step 3: Apply Labels via MCP

分類に基づいてラベルを適用すること：

```
MCP tool: add_labels
Parameters:
  - owner: [オーナー]
  - repo: [リポジトリ名]
  - issue_number: [イシュー番号]
  - labels: ["bug", "priority: high"]
```

**重要**: 既存のラベルを上書きしないこと。追加のみ行うこと。

---

## Step 4: Assign Issues

担当者を割り当てる場合：

```
MCP tool: add_assignees
Parameters:
  - owner: [オーナー]
  - repo: [リポジトリ名]
  - issue_number: [イシュー番号]
  - assignees: ["username"]
```

担当者が不明な場合は割り当てをスキップし、`needs-triage` ラベルを付けること。

---

## Step 5: Output Triage Summary

処理完了後、以下の形式でサマリーを出力すること：

```
## トリアージサマリー

処理イシュー数: XX
- bug: X件 (critical: X, high: X, medium: X)
- feature: X件
- question: X件
- documentation: X件

### 要対応（Critical）
- #[番号]: [タイトル] → [担当者 or 未割当]

### 次スプリント候補（High）
- #[番号]: [タイトル] → [担当者 or 未割当]
```

---

## Examples

### Example 1: 全オープンイシューのトリアージ

**User says:** "今日追加されたイシューをトリアージして"

**Actions:**
1. 直近24時間のイシューを MCP で取得
2. 各イシューのタイトル・本文を読んで分類
3. ラベルを MCP で適用
4. サマリーを出力

**Result:** ラベル付きのトリアージサマリーが生成される

### Example 2: 特定リポジトリの整理

**User says:** "my-org/backend のイシューを整理して、バグだけ優先度を付けて"

**Actions:**
1. `my-org/backend` のオープンイシューを取得
2. `bug` ラベルのあるイシューをフィルタリング
3. 優先度ラベルを適用
4. バグのみのサマリーを出力

---

## Troubleshooting

### MCP connection failed
**Cause:** GitHub MCP サーバーが接続されていない  
**Solution:**
1. Settings > Extensions > GitHub を確認
2. 「Connected」ステータスを確認
3. スキルなしで `list_issues` を直接呼び出してテスト

### Permission denied (403)
**Cause:** リポジトリへの write 権限がない  
**Solution:** リポジトリの Settings > Collaborators で権限を確認する

### Rate limit exceeded
**Cause:** GitHub API のレート制限に達した  
**Solution:** 1時間待つか、per_page を 10 に減らして再実行する
