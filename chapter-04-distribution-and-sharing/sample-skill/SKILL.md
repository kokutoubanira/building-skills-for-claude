---
name: meeting-notes-assistant
description: >
  Structures and summarizes meeting notes into action items, decisions, and
  follow-ups. Use when user says "summarize meeting", "format meeting notes",
  "create action items", "write up the meeting", or pastes raw meeting notes.
  Outputs clean Markdown with owners and deadlines.
license: MIT
metadata:
  author: handson-sample
  version: 1.0.0
  category: document-creation
---

# Meeting Notes Assistant

## Overview

会議メモを構造化されたMarkdownドキュメントに変換します。
アクションアイテム・決定事項・フォローアップを抽出し、
担当者と期限を明確にした議事録を生成します。

---

## Step 1: Parse Raw Notes

提供された会議メモを読み込み、以下を識別すること：

- **参加者**: 名前・役職
- **議題**: 話し合われたトピック
- **決定事項**: 「〜することにした」「〜に決まった」などの表現
- **アクションアイテム**: 「〜する」「〜をお願いしたい」などの ToDo
- **未解決事項**: 結論が出なかった議題
- **次回会議**: 日時・場所・議題（言及されている場合）

情報が不明確な場合は、該当箇所を `[要確認]` と記載すること。

---

## Step 2: Generate Structured Document

以下のテンプレートに従ってドキュメントを生成すること：

```markdown
# 議事録: [会議タイトル]

**日時**: YYYY年MM月DD日 HH:MM〜HH:MM  
**場所**: [場所 or オンライン]  
**参加者**: [名前], [名前], ...  
**記録者**: [名前]

---

## 📋 アジェンダ

1. [議題1]
2. [議題2]

---

## ✅ 決定事項

| # | 内容 | 決定者 |
|---|------|--------|
| 1 | [決定内容] | [名前] |

---

## 📌 アクションアイテム

| # | タスク | 担当者 | 期限 | ステータス |
|---|--------|--------|------|-----------|
| 1 | [タスク内容] | [名前] | [期限] | 未着手 |

---

## 💬 議論の要約

### [議題1]
[要約]

### [議題2]
[要約]

---

## ❓ 未解決事項

- [未解決の課題] → 担当: [名前], 期限: [日付]

---

## 📅 次回会議

- **日時**: [日時 or 未定]
- **場所**: [場所]
- **議題（予定）**: [議題]
```

---

## Step 3: Quality Check

出力前に以下を確認すること：

- [ ] すべてのアクションアイテムに担当者が割り当てられている
- [ ] 期限が不明な場合は `[要確認]` と記載している
- [ ] 決定事項と意見（未決）を混在させていない
- [ ] 参加者全員が記載されている
- [ ] 会議の日時が正確に反映されている

---

## Examples

### Example 1: 簡単な会議メモ

**User says:** 「昨日の会議メモを整理して」  
（以下のメモを貼り付け）
```
参加: 田中、鈴木、山田
・新機能のリリースは来月15日に決定
・鈴木さんがテスト計画を今週末までに作成
・UIデザインはまだ未定、山田さんが確認する
```

**Actions:**
1. 参加者・決定事項・アクションアイテムを識別
2. テンプレートに当てはめて構造化
3. Quality Check を実施

**Result:** 担当者・期限付きの構造化された議事録

### Example 2: 英語と日本語が混在するメモ

**User says:** "Format these meeting notes"（英語・日本語混在のメモ）

**Actions:**
1. 言語を統一（主要言語に合わせる）
2. 同様のテンプレートで構造化

---

## Troubleshooting

### アクションアイテムの担当者が不明
**Cause:** メモに担当者が明記されていない  
**Solution:** `担当: [要確認]` と記載し、ユーザーに確認を促す

### 日時情報が不足している
**Cause:** メモに日付・時刻が含まれていない  
**Solution:** `[要確認]` を記載し、ユーザーに補完を依頼する

### メモが非常に長い（100行以上）
**Cause:** 長時間の会議や複数の会議が混在  
**Solution:** 会議を分けて提供するよう依頼するか、セクションごとに分割処理する
