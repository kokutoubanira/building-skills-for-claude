# Chapter 03: Testing & Iteration — スキルをテストして改善する

> 📖 **対応 PDF セクション**: Chapter 3 Testing and iteration（pp. 14–17）

---

## スキルのテストはどのくらい厳密にすべきか？

公式ガイドはこう述べています。

> *"Choose the approach that matches your quality requirements and the visibility of your skill. A skill used internally by a small team has different testing needs than one deployed to thousands of enterprise users."*

スキルのテストは目的に応じて3段階あります。

| アプローチ | 使いどころ | セットアップ |
|-----------|-----------|------------|
| **手動テスト**（Claude.ai で直接実行） | 初期開発・高速な反復 | 不要 |
| **スクリプトテスト**（Claude Code で自動化） | 変更後の再現可能な検証 | 軽量 |
| **プログラマティックテスト**（Skills API） | 組織デプロイ前の大規模評価 | 本格的 |

### 公式が推奨する進め方

> *"Iterate on a single challenging task until Claude succeeds, then extract the winning approach into a skill."*

まず単一の難しいタスクで Claude が成功するまで反復し、そのアプローチをスキルに落とし込む。これが最も効率的な方法です。

---

## テストの3領域

### 1. トリガーテスト（Triggering Tests）

**目的**: スキルが「正しいときに自動ロードされ、無関係なときはロードされない」ことを確認する

公式ガイドのサンプルテストスイートです。

```yaml
# テストすべきクエリ（スキルがロードされるべき）
Should trigger:
  - "Help me set up a new ProjectHub workspace"
  - "I need to create a project in ProjectHub"
  - "Initialize a ProjectHub project for Q4 planning"

# テストすべきクエリ（スキルがロードされるべきでない）
Should NOT trigger:
  - "What's the weather in San Francisco?"
  - "Help me write Python code"
  - "Create a spreadsheet"   # ProjectHub スキルがシートを扱わない場合
```

**目標値**: 関連クエリの **90%** でスキルが自動起動すること

このリポジトリのテストケースは `test-suites/sample_test_cases.json` に定義されています。

```json
{
  "skill_name": "sprint-planning-workflow",
  "should_trigger": [
    "今週のスプリント計画を立てて",
    "Help me plan this sprint",
    "Create sprint tasks for next week"
  ],
  "should_not_trigger": [
    "天気を教えて",
    "Pythonのコードを書いて"
  ]
}
```

**テストを実行する:**

```powershell
python chapter-03-testing-and-iteration/test_skill_trigger.py `
  --skill chapter-02-planning-and-design/skill-templates/workflow-automation `
  --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json
```

API キーなしでも動作します（ヒューリスティック判定モードにフォールバック）。

実行結果の見方：

```
▶ Should Trigger テスト（10件）
  ✅  PASS: 'Help me plan this sprint'
  ❌  FAIL: '今週のスプリント計画を立てて' → トリガーされませんでした

📊 結果サマリー
   成功率: 50.0%
❌  大幅な改善が必要（目標: 90%以上）
→ description の 'Use when' 節に日本語トリガーフレーズを追加してください
```

---

### 2. 機能テスト（Functional Tests）

**目的**: スキルが正しい出力を生成し、ワークフローが完結することを確認する

PDF が示すテストケースの形式（Given/When/Then）：

```
Test: Create project with 5 tasks

Given:
  - Project name: "Q4 Planning"
  - 5 task descriptions provided

When:
  - Skill executes workflow

Then:
  - Project created in ProjectHub
  - 5 tasks created with correct properties
  - All tasks linked to project
  - No API errors
```

**テストを実行する:**

```powershell
# ドライランモード（API キー不要）
python chapter-03-testing-and-iteration/test_skill_function.py `
  --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json

# 実際の API で実行する場合（.env に ANTHROPIC_API_KEY が必要）
python chapter-03-testing-and-iteration/test_skill_function.py `
  --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json `
  --api
```

---

### 3. パフォーマンス比較

**目的**: スキルを使うことで実際に改善されていることを数値で示す

PDF の比較例：

| 指標 | スキルなし | スキルあり |
|------|-----------|-----------|
| バックアンドフォース回数 | 15回 | 2回 |
| 失敗 API 呼び出し | 3回 | 0回 |
| 消費トークン | 12,000 | 6,000 |

---

## skill-creator スキルを使う方法

PDF の「Using the skill-creator skill」で紹介されています。

Claude.ai で利用できる公式スキルで、次のことができます。

| 機能 | 内容 |
|------|------|
| スキルの生成 | 自然言語からの説明で SKILL.md を生成 |
| レビュー | よくある問題（曖昧な description、トリガーなし等）を指摘 |
| 反復改善 | エッジケースの失敗例を渡して改善案を提案 |

使い方：

```
"Use the skill-creator skill to help me build a skill for [your use case]"
```

> ⚠️ skill-creator はスキルの設計・改善を支援しますが、自動テストの実行や定量的な評価結果の生成はしません。

---

## テスト結果を元に改善するサイクル

スキルは「作って終わり」ではなく、**テスト結果を見ながら反復改善するドキュメント**です。

### アンダートリガー（スキルが自動起動しない）の対処

**症状のサイン:**
- ユーザーが手動でスキルを有効化している
- 「このスキルはいつ使えばいい？」という質問が来る

**対処法:**
```yaml
# 修正前
description: Manages sprint planning.

# 修正後 — トリガーフレーズを具体的に追加
description: Manages sprint planning workflow including task prioritization
  and sprint setup. Use when user says "plan sprint", "スプリント計画",
  "create sprint tasks", "set up sprint", or asks to "prioritize backlog".
```

**デバッグテクニック（PDF p.25 より）:**
```
Claude に直接聞く:
「[スキル名] スキルはいつ使いますか？」
→ Claude が description をそのまま引用するので、
  何がトリガーとして機能しているかを確認できる
```

---

### オーバートリガー（無関係なクエリでスキルが起動する）の対処

**症状のサイン:**
- ユーザーがスキルを無効化する
- 目的と異なるタスクでスキルが起動する

**対処法:**
```yaml
# ネガティブトリガーを追加する
description: Advanced data analysis for CSV files. Use for statistical modeling,
  regression, clustering. Do NOT use for simple data exploration
  (use data-viz skill instead).

# または、より具体的なユースケースを記述する
description: PayFlow payment processing for e-commerce. Use specifically for
  online payment workflows, not for general financial queries.
```

---

### 実行の問題（指示が守られない）の対処

**症状のサイン:**
- スキルは起動するが出力が不安定
- API 呼び出しが失敗する

**対処法:**
- 重要な指示を SKILL.md の **先頭** に移動する
- 「## Important」「## Critical」などのヘッダーで目立たせる
- 曖昧な表現を具体的なコマンドに置き換える

```markdown
# ❌ Bad
Make sure to validate things properly.

# ✅ Good
CRITICAL: Before calling create_project, verify:
- Project name is non-empty
- At least one team member assigned
- Start date is not in the past
```

---

## 自動診断ツールを使う

Chapter 05 の `troubleshoot.py` を使えば、テスト結果を待たずにスキルの問題を自動検出できます。

```powershell
python chapter-05-patterns-and-troubleshooting/troubleshoot.py `
  --skill chapter-02-planning-and-design/skill-templates/workflow-automation
```

---

## まとめ

| 概念 | ポイント |
|------|---------|
| テストの3段階 | 手動 → スクリプト → API の順でニーズに合わせて選ぶ |
| トリガーテスト | 関連クエリの 90% で自動起動することを目標に |
| 機能テスト | Given/When/Then 形式で期待される出力を定義する |
| 改善サイクル | アンダー/オーバートリガー・実行問題それぞれに対処法がある |
| デバッグ技法 | Claude に「このスキルはいつ使いますか？」と聞くと description が返ってくる |

次は **Chapter 04: Distribution & Sharing** でスキルの配布方法を学びます。
