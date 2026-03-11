# Chapter 02: Planning & Design — スキルを設計する

> 📖 **対応 PDF セクション**: Chapter 2 Planning and design（pp. 7–13）

---

## 設計は「コードを書く前」から始まる

公式ガイドはこう述べています。

> *"Before writing any code, identify 2-3 concrete use cases your skill should enable."*

スキルの設計で最初にやることは、抽象的な「機能」を考えることではなく、**ユーザーが実際にやりたいこと（ユースケース）を具体的に書き出すこと**です。

### ユースケース定義の書き方

PDF が示すテンプレートはこちらです。

```
Use Case: Project Sprint Planning

Trigger: User says "help me plan this sprint" or "create sprint tasks"

Steps:
  1. Fetch current project status from Linear (via MCP)
  2. Analyze team velocity and capacity
  3. Suggest task prioritization
  4. Create tasks in Linear with proper labels and estimates

Result: Fully planned sprint with tasks created
```

自分のスキルを設計するときに自問する4つの問い（PDF より）：

1. ユーザーは何を達成したいのか？
2. そのためにどんなマルチステップのワークフローが必要か？
3. どのツールが必要か（Claude の組み込み機能 or MCP）？
4. どのドメイン知識やベストプラクティスを埋め込むべきか？

→ `use_case_worksheet.md` を開いて、自分のユースケースを記入してみましょう。

---

## 3つのスキルカテゴリ

Anthropic は実際に作られたスキルを観察して、3つの典型的なカテゴリを定義しています。

---

### Category 1: Document & Asset Creation（ドキュメント・アセット作成）

**一言で言うと**: 毎回同じ品質の成果物を出力するスキル

> *"Create distinctive, production-grade frontend interfaces with high design quality. Use when building web components, pages, artifacts, posters, or applications."*  
> — Anthropic 公式の `frontend-design` スキルより

**主な特徴:**

- スタイルガイドやブランド標準を frontmatter や references/ に埋め込む
- 最終化前のクオリティチェックリストをスキル内に持つ
- 外部ツール不要（Claude の組み込みコード実行・ドキュメント生成機能を活用）

**テンプレート**: `skill-templates/doc-asset-creation/SKILL.md`

---

### Category 2: Workflow Automation（ワークフロー自動化）

**一言で言うと**: 複数ステップのプロセスを一貫した手順で自動実行するスキル

> *"Interactive guide for creating new skills. Walks the user through use case definition, frontmatter generation, instruction writing, and validation."*  
> — Anthropic 公式の `skill-creator` スキルより

**主な特徴:**

- 各ステップにバリデーションゲートを設ける（前のステップが成功した場合のみ次へ進む）
- よくある構造にはテンプレートを用意する
- 反復的な改善ループを組み込む

**テンプレート**: `skill-templates/workflow-automation/SKILL.md`

---

### Category 3: MCP Enhancement（MCP 強化）

**一言で言うと**: MCP サーバーが提供するツールアクセスに「使い方の知識」を追加するスキル

> *"Automatically analyzes and fixes detected bugs in GitHub Pull Requests using Sentry's error monitoring data via their MCP server."*  
> — Sentry 製の `sentry-code-review` スキルより

**主な特徴:**

- 複数の MCP ツール呼び出しを順番に調整する
- ユーザーが毎回指定する必要のあるコンテキストを先回りして提供する
- よくある MCP エラーのハンドリングを記述する

**テンプレート**: `skill-templates/mcp-enhancement/SKILL.md`

---

## 成功基準を定義する

スキルを作る前に「どうなれば成功か」を決めておきます。PDF の「Define success criteria」では、次の指標が紹介されています。

### 定量的な指標

| 指標 | 目標値 | 計測方法 |
|------|--------|---------|
| スキルのトリガー率 | 関連クエリの 90% でスキルが自動起動 | 10〜20 個のテストクエリを実行して記録 |
| ワークフローのツール呼び出し数 | スキルなし比で削減 | スキルあり/なしで同じタスクを実行して比較 |
| API エラー率 | ワークフロー中 0 件 | MCP サーバーログを監視 |

### 定性的な指標

- ユーザーが次のステップを Claude に促す必要がない
- ベータユーザーからのフィードバックが良好

> **注意**: 公式ガイドは「これらはおおまかな目安であり、感覚的な評価も含まれる」と正直に書いています。厳密すぎず、まず動かすことを優先しましょう。

---

## SKILL.md 本文の推奨構造（詳細版）

PDF の「Recommended structure」（p.12）に沿った完全なテンプレートです。

````markdown
---
name: your-skill
description: |
  [What it does]. Use when user says "[trigger phrase 1]", "[trigger phrase 2]",
  or asks to "[verb + object]".
---

# スキル名

## Overview
（スキルの目的を1〜2文で説明）

## Step 1: 最初の主要ステップ
明確な説明。

```bash
python scripts/fetch_data.py --project-id PROJECT_ID
```
期待される出力: [成功した場合の結果]

## Step 2: 次のステップ
...

## Examples

### Example 1: よくあるシナリオ
**User says:** "..."
**Actions:**
1. ...
2. ...
**Result:** ...

## Troubleshooting

### Error: [よくあるエラーメッセージ]
**Cause:** [原因]
**Solution:** [解決策]
````

### 指示の書き方で差がつくポイント（PDF p.13 より）

**具体的かつアクション可能に書く:**

```markdown
# ✅ Good
Run `python scripts/validate.py --input {filename}` to check data format.
If validation fails, common issues include:
- Missing required fields (add them to the CSV)
- Invalid date formats (use YYYY-MM-DD)

# ❌ Bad
Validate the data before proceeding.
```

**エラーハンドリングを含める:**

```markdown
## MCP Connection Failed

If you see "Connection refused":
1. Verify MCP server is running: Check Settings > Extensions
2. Confirm API key is valid
3. Try reconnecting: Settings > Extensions > [Your Service] > Reconnect
```

---

## テンプレートを実際に確認する

このリポジトリには3つのカテゴリのテンプレートがあります。

```powershell
# 各テンプレートをバリデーターで確認する
python chapter-01-fundamentals/validate_skill.py chapter-02-planning-and-design/skill-templates/doc-asset-creation
python chapter-01-fundamentals/validate_skill.py chapter-02-planning-and-design/skill-templates/workflow-automation
python chapter-01-fundamentals/validate_skill.py chapter-02-planning-and-design/skill-templates/mcp-enhancement
```

各 SKILL.md を開いて、構造と description の書き方を参照してください。

---

## Copilot Chat でスキル設計を加速する

スキルのドラフトができたら、Copilot Chat に依頼してみましょう。

```
# description を改善させる
このSKILL.mdのdescriptionを見て、
より具体的なトリガーフレーズを追加した改善版を書いてください。

# ステップを追加させる
このワークフロースキルに、Step 3としてエラーリカバリーの手順を追加してください。

# クオリティチェックリストを追加させる
このドキュメント生成スキルに、最終出力前のクオリティチェックセクションを追加してください。
```

---

## まとめ

| 概念 | ポイント |
|------|---------|
| ユースケース定義 | コードを書く前に「トリガー・ステップ・結果」を明文化する |
| 3カテゴリ | Document / Workflow / MCP Enhancement のどれかに分類して設計する |
| 成功基準 | トリガー率 90% を目安に、定量・定性の両面で設定する |
| SKILL.md の構造 | Overview → Steps → Examples → Troubleshooting の順で記述する |
| 指示の具体性 | 「コマンドを実行する」ではなく「`script.py --flag value` を実行する」 |

次は **Chapter 03: Testing & Iteration** でスキルのテスト方法を学びます。
