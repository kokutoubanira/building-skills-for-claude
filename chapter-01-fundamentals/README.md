# Chapter 01: Fundamentals — Skills の基礎を理解する

> 📖 **対応 PDF セクション**: Introduction / Chapter 1 Fundamentals（pp. 3–6）

---

## Skills とは何か？

公式ガイドの定義はシンプルです。

> *"A skill is a set of instructions — packaged as a simple folder — that teaches Claude how to handle specific tasks or workflows."*

一言でいえば、**「Claude への再利用可能な指示書」** です。

毎回の会話でプロセスを説明し直す代わりに、スキルとして一度教えておけば、Claude は以後の会話で自動的にその知識を活用します。

### Skills が特に有効な場面

公式ガイドが挙げるユースケースを整理すると次のとおりです。

| ユースケース | 具体例 |
|---|---|
| 繰り返し発生するワークフロー | スプリント計画、定例レポート作成 |
| 一貫したドキュメント生成 | チームのスタイルガイドに従ったデザイン |
| マルチステッププロセス | 顧客オンボーディング（アカウント作成→支払い設定→ウェルカムメール） |
| MCP 統合の強化 | ツールへのアクセス（MCP）＋使い方の知識（Skill）を組み合わせる |

---

## スキルのフォルダ構造

スキルは以下のフォルダ構造で構成されます。

```
your-skill-name/          ← kebab-case で命名（必須）
├── SKILL.md              ← 必須（大文字・完全一致）
├── scripts/              ← オプション：Python, Bash など実行可能コード
│   └── process_data.py
├── references/           ← オプション：Claude が必要に応じて参照するドキュメント
│   └── api-guide.md
└── assets/               ← オプション：テンプレート・フォントなど出力に使うファイル
    └── report-template.md
```

### ⚠️ 絶対に守る命名ルール

PDF の「Critical rules」セクションには次のルールが明記されています。

| 対象 | 正しい例 ✅ | 誤った例 ❌ |
|------|-----------|-----------|
| フォルダ名 | `notion-project-setup` | `Notion Project Setup` / `notion_project_setup` / `NotionProjectSetup` |
| SKILL.md | `SKILL.md` | `SKILL.MD` / `skill.md` / `Skill.md` |
| README.md | スキルフォルダ内に置かない | `README.md` をスキルフォルダ内に配置する |

> **なぜ README.md を置いてはいけないのか？**  
> スキルフォルダ内のすべてのファイルは Claude がコンテキストとして読み込む対象です。スキルフォルダ内の README.md はアップロード後に問題の原因になります。GitHub で配布する場合は、リポジトリのルートに README.md を置くのは問題ありません。

---

## Progressive Disclosure（段階的開示）とは

Skills の核心的な設計原則です。PDF の「Core design principles」で説明されています。

```
┌─────────────────────────────────────────────────────┐
│ Level 1: YAML frontmatter                           │
│   → 常に Claude の system prompt に読み込まれる        │
│   → 「いつこのスキルを使うか」を判断するための最小情報  │
└─────────────────────────────────────────────────────┘
          ↓ スキルが関連すると判断されたとき
┌─────────────────────────────────────────────────────┐
│ Level 2: SKILL.md の本文                            │
│   → フルの手順・ガイダンスを読み込む                  │
└─────────────────────────────────────────────────────┘
          ↓ Claude が必要と判断したとき
┌─────────────────────────────────────────────────────┐
│ Level 3: references/ 内のリンクされたファイル         │
│   → 詳細ドキュメント・APIガイドなどを必要に応じて参照  │
└─────────────────────────────────────────────────────┘
```

この3段階構造により、**トークン消費を最小化しながら専門知識を提供できます**。

---

## YAML frontmatter の書き方

frontmatter は Claude がスキルを自動的に起動するかどうかを判断する「センサー」です。ここが最も重要な部分です。

### 最小構成（これだけでも動く）

```yaml
---
name: your-skill-name
description: What it does. Use when user asks to [specific phrases].
---
```

### フル構成（オプションフィールドを含む）

```yaml
---
name: sprint-planning-workflow
description: |
  Manages sprint planning workflow including task prioritization and sprint setup.
  Use when user says "plan sprint", "create sprint tasks", or "help with sprint planning".
license: MIT
allowed-tools: "Bash(python:*) WebFetch"
metadata:
  author: YourName
  version: 1.0.0
  mcp-server: linear
---
```

### description フィールドの書き方ルール

PDF の「Field requirements」に次のとおり明記されています。

```
MUST include BOTH:
  - What the skill does  ← 何をするか
  - When to use it       ← いつ使うか（トリガー条件）
```

| ルール | 内容 |
|--------|------|
| 文字数 | 1024文字以内 |
| XML タグ | `<` `>` は使用禁止（frontmatter は system prompt に展開されるため） |
| スキル名 | `claude` / `anthropic` を含めない（予約済み） |
| トリガーフレーズ | ユーザーが実際に言いそうな言葉を具体的に含める |

### Good vs Bad の実例（PDF p.11 より）

```yaml
# ✅ Good — 具体的かつアクション可能
description: Analyzes Figma design files and generates developer handoff documentation.
  Use when user uploads .fig files, asks for "design specs", "component documentation",
  or "design-to-code handoff".

# ❌ Bad — 曖昧すぎる
description: Helps with projects.

# ❌ Bad — トリガーフレーズがない
description: Creates sophisticated multi-page documentation systems.
```

---

## SKILL.md 本文の推奨構造

PDF の「Writing the main instructions」（p.12）が推奨するテンプレートです。

````markdown
---
name: your-skill
description: [What it does + When to use it]
---

# スキル名

## Overview
（1〜2文でスキルの目的を説明）

## Step 1: 最初のステップ
明確な説明。

```bash
python scripts/fetch_data.py --project-id PROJECT_ID
```
期待される出力: [成功した場合の結果を記述]

## Examples

### Example 1: よくあるシナリオ
**User says:** "Set up a new marketing campaign"
**Actions:**
1. Fetch existing campaigns via MCP
2. Create new campaign with provided parameters
**Result:** Campaign created with confirmation link

## Troubleshooting

### Error: [よくあるエラーメッセージ]
**Cause:** [原因]
**Solution:** [解決策]
````

PDF が強調するベストプラクティスをまとめると：

- **具体的かつアクション可能** に書く（「データをバリデートする」ではなく「`scripts/validate.py` を実行する」）
- 重要な指示は **先頭に置く**（後半は読まれない可能性がある）
- 詳細なドキュメントは `references/` に移して **リンクで参照** する（Progressive Disclosure の Level 3）

---

## 実際に動かしてみる

このリポジトリには `my-first-skill/SKILL.md` という練習用テンプレートが用意されています。

```
chapter-01-fundamentals/
└── my-first-skill/
    └── SKILL.md   ← ここを編集して自分のスキルを作る
```

### ① SKILL.md を開いて編集する

`my-first-skill/SKILL.md` を開き、frontmatter の `name` と `description` を自分のユースケースで書き換えます。

GitHub Copilot を活用する場合は、ファイル内に次のようなコメントを書くと補完が働きます。

```markdown
<!-- TODO: Create a SKILL.md for a skill that helps with sprint planning in Jira -->
```

### ② バリデーターで検証する

スキルが技術要件を満たしているかを自動検証できます。

```powershell
# ワークスペースのルートで実行する
python chapter-01-fundamentals/validate_skill.py chapter-01-fundamentals/my-first-skill
```

バリデーターは次の項目をチェックします。

| チェック項目 | 内容 |
|---|---|
| フォルダ名 | kebab-case かどうか |
| SKILL.md の存在 | 正確なスペル（大文字）かどうか |
| frontmatter デリミタ | `---` が正しく閉じているか |
| name フィールド | kebab-case かどうか |
| description の長さ | 1024文字以内か |
| XML タグ | `<` `>` が含まれていないか |
| トリガーフレーズ | 「Use when」節があるか |

実行すると次のような出力が得られます。

```
============================================================
  🔍 Skills 構造バリデーション
============================================================
  ✅  PASS   : フォルダ名が kebab-case
  ✅  PASS   : SKILL.md が存在する
  ✅  PASS   : YAML frontmatter の --- デリミタが正しい
  ✅  PASS   : description の長さが適切
  ✅  すべての検証をパスしました！
```

### ③ Copilot Chat でフィードバックをもらう

スキルを書き終えたら、VS Code の Copilot Chat（`Ctrl+Shift+I`）で確認できます。

```
このSKILL.mdのdescriptionを見て、
トリガーフレーズが十分か、改善点があれば教えてください。
```

---

## MCP を使うスキルについて（補足）

PDF の「For MCP Builders: Skills + Connectors」では、MCP との関係をこう説明しています。

| 役割 | 担当 |
|------|------|
| MCP（接続性） | Claude をサービス（Notion / Linear / Slack 等）に接続する。リアルタイムのデータアクセスとツール呼び出しを提供する |
| Skills（知識） | Claude にそのサービスの使い方を教える。ワークフローとベストプラクティスを埋め込む |

MCP だけでは「何ができるか（What Claude can do）」しか伝わりません。Skills を組み合わせることで「どうやって使うか（How Claude should do it）」が加わります。

---

## まとめ

| 概念 | ポイント |
|------|---------|
| スキルとは | 繰り返しワークフローを Claude に教える再利用可能な指示書 |
| フォルダ構造 | SKILL.md（必須）＋ scripts/ references/ assets/（オプション） |
| Progressive Disclosure | frontmatter → 本文 → リンクファイル の3段階でトークンを節約 |
| YAML frontmatter | description に「何をするか」＋「いつ使うか」を必ず含める |
| 命名ルール | kebab-case・スキルフォルダ内に README.md を置かない |

次は **Chapter 02: Planning & Design** でスキルの設計プロセスを学びます。
