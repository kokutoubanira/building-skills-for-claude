# Chapter 05: Patterns & Troubleshooting — 実装パターンと問題解決

> 📖 **対応 PDF セクション**: Chapter 5 Patterns and troubleshooting（pp. 21–27）

---

## パターンが生まれた背景

> *"These patterns emerged from skills created by early adopters and internal teams. They represent common approaches we've seen work well, not prescriptive templates."*

5つのパターンは Anthropic の内部チームと早期採用者が実際に作ったスキルから観察されたものです。決まった型ではなく、「こういうアプローチがうまく機能した」という知見の集合体です。

---

## Problem-first vs Tool-first — どちらの発想で設計するか

公式ガイドは「ホームセンター」のアナロジーで説明しています。

> *"You might walk in with a problem — 'I need to fix a kitchen cabinet' — and an employee points you to the right tools. Or you might pick out a new drill and ask how to use it for your specific job."*

| アプローチ | 発想 | 向いているケース |
|-----------|------|----------------|
| **Problem-first** | ユーザーが「問題・成果」を述べる → スキルが適切な MCP ツールを順番に呼び出す | ユーザーがツールを知らなくてもいい |
| **Tool-first** | 「Notion MCP がある」 → スキルが最適な使い方を教える | ユーザーはすでにツールを持っている |

どちらのアプローチかを意識すると、以下のパターンのどれを選ぶかが見えてきます。

---

## Pattern 1: Sequential Workflow Orchestration（順次ワークフロー）

**使いどころ**: ユーザーが複数のステップを特定の順序で実行する必要がある場合

PDF が示すサンプル構造です。

```markdown
## Workflow: Onboard New Customer

## Step 1: Create Account
Call MCP tool: `create_customer`
Parameters: name, email, company

## Step 2: Setup Payment
Call MCP tool: `setup_payment_method`
Wait for: payment method verification

## Step 3: Create Subscription
Call MCP tool: `create_subscription`
Parameters: plan_id, customer_id (from Step 1)

## Step 4: Send Welcome Email
Call MCP tool: `send_email`
Template: welcome_email_template
```

**Key Techniques（PDF より）:**
- 明示的なステップ順序
- ステップ間の依存関係の記述
- 各ステージでのバリデーション
- 失敗時のロールバック手順

**実例スキル**: [`skill-examples/01-sequential-workflow/SKILL.md`](./skill-examples/01-sequential-workflow/SKILL.md)

```powershell
python chapter-01-fundamentals/validate_skill.py `
  chapter-05-patterns-and-troubleshooting/skill-examples/01-sequential-workflow
```

---

## Pattern 2: Multi-MCP Coordination（複数 MCP の協調）

**使いどころ**: ワークフローが Figma、Drive、Linear、Slack など複数のサービスにまたがる場合

PDF が示すデザイン→開発ハンドオフの例です。

```markdown
## Phase 1: Design Export（Figma MCP）
1. Export design assets from Figma
2. Generate design specifications
3. Create asset manifest

## Phase 2: Asset Storage（Drive MCP）
1. Create project folder in Drive
2. Upload all assets
3. Generate shareable links

## Phase 3: Task Creation（Linear MCP）
1. Create development tasks
2. Attach asset links to tasks
3. Assign to engineering team

## Phase 4: Notification（Slack MCP）
1. Post handoff summary to #engineering
2. Include asset links and task references
```

**Key Techniques（PDF より）:**
- フェーズの明確な分離
- MCP をまたいだデータの受け渡し
- 次のフェーズに進む前のバリデーション
- 一元的なエラーハンドリング

**実例スキル**: [`skill-examples/02-multi-mcp-coordination/SKILL.md`](./skill-examples/02-multi-mcp-coordination/SKILL.md)

---

## Pattern 3: Iterative Refinement（反復的改善）

**使いどころ**: 繰り返しによって出力品質が向上する場合（レポート生成、コードレビューなど）

```markdown
## Initial Draft
1. Fetch data via MCP
2. Generate first draft report
3. Save to temporary file

## Quality Check
1. Run validation script: `scripts/check_report.py`
2. Identify issues:
   - Missing sections
   - Inconsistent formatting
   - Data validation errors

## Refinement Loop
1. Address each identified issue
2. Regenerate affected sections
3. Re-validate
4. Repeat until quality threshold met

## Finalization
1. Apply final formatting
2. Generate summary
3. Save final version
```

**Key Techniques（PDF より）:**
- 明確なクオリティ基準の定義
- バリデーションスクリプトによる自動チェック
- 「いつ反復をやめるか」の基準

**実例スキル**: [`skill-examples/03-iterative-refinement/SKILL.md`](./skill-examples/03-iterative-refinement/SKILL.md)

---

## Pattern 4: Context-Aware Tool Selection（文脈に応じたツール選択）

**使いどころ**: 同じ成果（ファイルを保存する）に対して、文脈によって使うツールが変わる場合

```markdown
## Decision Tree
1. Check file type and size
2. Determine best storage location:
   - Large files (>10MB):     Use cloud storage MCP
   - Collaborative docs:      Use Notion/Docs MCP
   - Code files:              Use GitHub MCP
   - Temporary files:         Use local storage

## Execute Storage
Based on decision:
- Call appropriate MCP tool
- Apply service-specific metadata
- Generate access link

## Provide Context to User
Explain why that storage was chosen
```

**Key Techniques（PDF より）:**
- 明確な分岐条件
- フォールバックオプション
- ユーザーへの選択理由の説明（透明性）

**実例スキル**: [`skill-examples/04-context-aware-tool-selection/SKILL.md`](./skill-examples/04-context-aware-tool-selection/SKILL.md)

---

## Pattern 5: Domain-Specific Intelligence（ドメイン特化知識）

**使いどころ**: ツールアクセスだけでなく、専門知識（コンプライアンス・規制・業界ルール）が必要な場合

```markdown
## Before Processing（Compliance Check）
1. Fetch transaction details via MCP
2. Apply compliance rules:
   - Check sanctions lists
   - Verify jurisdiction allowances
   - Assess risk level
3. Document compliance decision

## Processing
IF compliance passed:
  - Call payment processing MCP tool
  - Apply appropriate fraud checks
  - Process transaction
ELSE:
  - Flag for review
  - Create compliance case

## Audit Trail
- Log all compliance checks
- Record processing decisions
- Generate audit report
```

**Key Techniques（PDF より）:**
- アクション前のドメインルール適用（「コンプライアンスが先」）
- 包括的な監査ログ
- 明確なガバナンス構造

**実例スキル**: [`skill-examples/05-domain-specific-intelligence/SKILL.md`](./skill-examples/05-domain-specific-intelligence/SKILL.md)

---

## 自動診断ツールで問題を検出する

`troubleshoot.py` はスキルを受け取って、よくある問題を自動検出します。

```powershell
python chapter-05-patterns-and-troubleshooting/troubleshoot.py `
  --skill chapter-02-planning-and-design/skill-templates/workflow-automation
```

診断結果の例：

```
================================================================
  🔧 スキル自動診断レポート
================================================================
  ✅ 正常 (13件)
     ✅ SKILL.md が存在する
     ✅ description にトリガー条件が含まれている
     ✅ ステップ構造が存在する
     ...
  ⚠️  警告 (1件)
     ⚠️  ネガティブトリガーが設定されていません
  ❌ 問題が検出されました (1件)
     [1] 症状: Invalid frontmatter エラー
         原因: frontmatter 内に XML タグが含まれています
         解決: < と > を frontmatter から除去してください
```

---

## トラブルシューティングガイド（PDF Chapter 5 を完全カバー）

### スキルがアップロードできない

**「Could not find SKILL.md」エラー:**

```
Cause: File not named exactly SKILL.md
Solution: Rename to SKILL.md (case-sensitive)
```

**「Invalid frontmatter」エラー:**

```yaml
# ❌ Wrong — デリミタがない
name: my-skill
description: Does things

# ❌ Wrong — 閉じていない引用符
name: my-skill
description: "Does things

# ✅ Correct
---
name: my-skill
description: Does things
---
```

**「Invalid skill name」エラー:**

```yaml
# ❌ Wrong
name: My Cool Skill

# ✅ Correct
name: my-cool-skill
```

---

### スキルが自動トリガーされない

**症状**: スキルが一度もロードされない

**クイックチェックリスト（PDF p.25 より）:**
- description が汎用的すぎないか？（「Helps with projects」はNGの典型）
- ユーザーが実際に言いそうなトリガーフレーズが含まれているか？
- 関連するファイルタイプが明記されているか（`.fig` / `.csv` など）？

**修正例:**

```yaml
# ❌ Before
description: Helps with projects.

# ✅ After
description: Manages sprint planning workflow for software teams.
  Use when user says "plan sprint", "create sprint tasks", "set up sprint",
  or "prioritize backlog".
```

---

### スキルが頻繁に誤トリガーされる

**解決策 1 — ネガティブトリガーを追加する（PDF p.25）:**

```yaml
description: Advanced data analysis for CSV files. Use for statistical modeling,
  regression, clustering. Do NOT use for simple data exploration
  (use data-viz skill instead).
```

**解決策 2 — スコープをより明確に絞る:**

```yaml
# ❌ Too broad
description: Processes documents.

# ✅ More specific
description: Processes PDF legal documents for contract review.
```

---

### MCP 接続の問題

**チェックリスト（PDF p.26 より）:**

1. MCP サーバーが接続されているか確認する
   - Claude.ai: Settings > Extensions > [Your Service] → "Connected" 表示を確認
2. 認証を確認する（API キーの有効期限・OAuth トークン）
3. MCP を独立してテストする
   ```
   「[Service] MCP を使って自分のプロジェクトを取得して」
   ```
   → これが失敗する場合、問題はスキルではなく MCP 側にある
4. ツール名がスキル内の記述と完全一致しているか確認する（大文字小文字も区別される）

---

### 手順が守られない

**原因 1 — 指示が長すぎる:**
重要な指示は先頭に置き、詳細は `references/` に移動する。

**原因 2 — 指示が埋もれている:**

```markdown
# ⚠️ IMPORTANT または ## CRITICAL ヘッダーで目立たせる
## CRITICAL: Before Calling create_project

Verify:
- Project name is non-empty
- At least one team member assigned
- Start date is not in the past
```

**原因 3 — 言語による曖昧さ（PDF の高度なテクニック）:**

> *"Code is deterministic; language interpretation isn't."*

重要なバリデーションは、指示ではなくスクリプトで実行させる。

```python
# scripts/validate.py で実行させる
python scripts/validate_project.py --name "{project_name}"
```

---

### レスポンスが遅い / 品質が低下する

**原因**: SKILL.md が大きすぎる、または多くのスキルが同時に有効になっている

**解決策（PDF p.27 より）:**
- `references/` に詳細ドキュメントを移して SKILL.md 本文は 5,000 ワード以下に保つ
- 同時に有効にするスキルは 20〜50 個以内を目安にする

```markdown
# SKILL.md 内での参照の仕方
For detailed API patterns, see `references/api-patterns.md`.
```

---

## まとめ

| パターン | 使いどころ |
|---------|---------|
| Sequential Workflow | 順序が決まったマルチステップ処理 |
| Multi-MCP Coordination | 複数サービスにまたがるワークフロー |
| Iterative Refinement | 反復によって品質が向上する出力 |
| Context-Aware Tool Selection | 文脈によって使うツールが変わる |
| Domain-Specific Intelligence | コンプライアンス・業界知識が必要 |

| トラブル | 対処 |
|---------|------|
| アップロードできない | SKILL.md の命名・frontmatter を確認 |
| トリガーされない | description に具体的なフレーズを追加 |
| 過剰トリガー | ネガティブトリガーを追加・スコープを絞る |
| MCP 失敗 | スキルを無効にして MCP 単独でテスト |
| 手順が守られない | 重要指示を先頭に・スクリプトで代替 |
| 遅い/品質低下 | SKILL.md を 5,000 ワード以下に・有効スキル数を減らす |
