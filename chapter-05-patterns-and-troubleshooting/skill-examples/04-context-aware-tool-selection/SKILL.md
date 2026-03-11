---
name: smart-file-storage
description: >
  Intelligently routes files to the optimal storage service based on file type,
  size, and collaboration needs. Use when user says "save this file",
  "store file", "upload document", "where should I save this", or
  "store my code file". Supports cloud storage, Notion, GitHub, and local.
license: MIT
metadata:
  author: handson-sample
  version: 1.0.0
  category: mcp-enhancement
---

# Smart File Storage

## Overview

**Pattern: Context-Aware Tool Selection**

ファイルの種類・サイズ・用途に基づいて、最適なストレージサービスを  
自動的に判断し、適切な MCP ツールを呼び出します。

---

## Decision Tree

ファイルを受け取ったら、以下の判断フローに従うこと：

```
入力: ファイル情報（名前・サイズ・種類・用途）
   ↓
1. ファイルサイズが 10MB を超える？
   → YES: クラウドストレージ MCP へ（後述: Large Files）

2. コードファイル（.py .js .ts .go .java など）？
   → YES: GitHub MCP へ（後述: Code Files）

3. チームで共同編集が必要？
   → YES: Notion/Docs MCP へ（後述: Collaborative Docs）

4. 一時的なファイル（temp・tmp・draft が名前に含まれる）？
   → YES: ローカルストレージへ（後述: Temporary Files）

5. その他のドキュメント（.pdf .docx .xlsx など）
   → クラウドストレージ MCP へ
```

---

## Large Files（>10MB）→ Cloud Storage MCP

```
MCP tool: cloud_storage_upload
Parameters:
  - file: {ファイル}
  - bucket: "team-assets"
  - path: "{year}/{month}/{filename}"
  - access: "team_only"
```

---

## Code Files → GitHub MCP

```
MCP tool: github_create_or_update_file
Parameters:
  - repo: "{推奨リポジトリ}"
  - path: "{適切なディレクトリ}/{filename}"
  - content: {ファイル内容}
  - commit_message: "Add {filename}"
  - branch: "main"
```

---

## Collaborative Docs → Notion/Docs MCP

```
MCP tool: notion_create_page
Parameters:
  - parent: "Team Workspace"
  - title: "{ドキュメントタイトル}"
  - content: {ファイル内容}
```

---

## Temporary Files → Local Storage

```
一時ファイルの場合、保存場所は以下を推奨：
- Windows: %TEMP%/{filename}
- Mac/Linux: /tmp/{filename}

注意: 一時ファイルは 24 時間後に削除される場合があります。
```

---

## Provide Context to User

保存完了後、なぜその場所を選んだかを説明すること：

```
📁 {filename} を {ストレージ名} に保存しました

理由: {判断した理由を一文で説明}
アクセスリンク: {URL（あれば）}
```

---

## Examples

### Example 1: 大きな動画ファイル

**User says:** "presentation_final_v3.mp4（45MB）を保存して"

**Decision:** サイズ > 10MB → Cloud Storage

**Result:** S3 / GCS にアップロード。「45MB のため、クラウドストレージに保存しました」

### Example 2: Python スクリプト

**User says:** "このデータ分析スクリプトを保存して"

**Decision:** .py ファイル → GitHub

**Result:** GitHub リポジトリにコミット

### Example 3: 判断が難しいケース

**User says:** "このメモを保存して（3KB のテキストファイル、チームで共有したい）"

**Decision:** チーム共有 → Notion

**Result:** Notion に作成し、「チーム共有のためNotionに保存しました」

---

## Troubleshooting

### どのストレージサービスも接続されていない
**Solution:** 接続されているサービスを確認し、ローカルストレージを代替として使用する

### ファイルサイズが不明
**Solution:** ファイル種別と用途から判断する（不明な場合はユーザーに確認）
