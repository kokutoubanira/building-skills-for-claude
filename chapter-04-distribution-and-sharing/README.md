# Chapter 04: Distribution & Sharing — スキルを配布・共有する

> 📖 **対応 PDF セクション**: Chapter 4 Distribution and sharing（pp. 18–20）

---

## なぜスキルの配布が重要なのか

公式ガイドはこう述べています。

> *"Skills make your MCP integration more complete. As users compare connectors, those with skills offer a faster path to value, giving you an edge over MCP-only alternatives."*

MCP だけを提供するより、スキルをセットで配布することで、ユーザーは「ツールをどう使うか」まで含めたソリューションを手に入れられます。

---

## 配布モデルの全体像（2026年1月時点）

### 個人ユーザーへの配布フロー

```
1. スキルフォルダを ZIP 圧縮する
   └─ README.md・__pycache__ などは含めない

2. Claude.ai にアップロードする
   └─ Settings > Capabilities > Skills > Upload Skill

3. スキルを有効化する

4. description の「Use when」フレーズで話しかけてテストする
```

### 組織レベルのデプロイ（2025年12月18日リリース）

管理者がワークスペース全体にスキルを一括展開できます。

- **自動更新**: 管理者が更新すれば全ユーザーに反映される
- **中央集権的な管理**: 誰がどのスキルを使うかをコントロールできる

---

## ZIP パッケージングのルール

| ルール | 内容 |
|--------|------|
| ✅ 含めるもの | SKILL.md、scripts/、references/、assets/ |
| ❌ 含めないもの | README.md（スキルフォルダ内）、`__pycache__`、`.git`、`.env` |
| ✅ フォルダ名 | kebab-case |

### スキルをパッケージ化する

```powershell
# sample-skill を ZIP に変換する
python chapter-04-distribution-and-sharing/package_skill.py `
  chapter-04-distribution-and-sharing/sample-skill

# 自分のスキルをパッケージ化する場合
python chapter-04-distribution-and-sharing/package_skill.py `
  chapter-02-planning-and-design/skill-templates/workflow-automation
```

実行結果の例：

```
============================================================
  📦 スキルをパッケージ化しています...
  入力: ...\sample-skill
  出力: ...\dist\sample-skill.zip
============================================================
  ✅  追加: sample-skill\assets\meeting-template.md
  ✅  追加: sample-skill\references\style-guide.md
  ✅  追加: sample-skill\scripts\extract_action_items.py
  ✅  追加: sample-skill\SKILL.md

  📊 パッケージ結果
     含まれるファイル: 4 個
     ZIP サイズ: 4,998 bytes (4.9 KB)

  🔍 ZIP 内容の確認
  ✅  SKILL.md が含まれている
  ✅  README.md は含まれていない（正しい）
  ✅  パッケージ化完了！
```

---

## GitHub での配布（推奨アプローチ）

PDF の「Recommended approach today」セクションが推奨する3ステップです。

### ステップ 1: GitHub にホストする

```
your-skills-repo/                  ← GitHub リポジトリのルート
├── README.md                      ← ✅ ここに README を置く（人間向け）
├── your-skill-name/               ← スキルフォルダ（README.md は置かない）
│   ├── SKILL.md
│   ├── scripts/
│   └── references/
└── docs/
    └── installation-guide.md
```

リポジトリの README.md には、インストール手順とスクリーンショットを含めましょう。

### ステップ 2: MCP ドキュメントにリンクする

MCP サーバーのドキュメントに「このスキルと一緒に使うと○○ができます」という説明を追加します。

```markdown
## Claude Skills で自動化する

このMCPサーバーと組み合わせて使えるスキルを提供しています。

→ [スキルをダウンロード](https://github.com/yourcompany/skills)

スキルを使うことで:
- スプリント計画が自動化される（手動15回 → 2回の確認のみ）
- API エラーが 3回 → 0回 に削減される
```

### ステップ 3: インストールガイドを作成する

PDF（p.20）が提示するテンプレートです。

```markdown
# [Your Service] スキルのインストール

1. スキルをダウンロードする
   - リポジトリをクローン: `git clone https://github.com/yourcompany/skills`
   - または Releases から ZIP をダウンロード

2. Claude にインストールする
   - Claude.ai > Settings > Skills を開く
   - "Upload skill" をクリック
   - スキルフォルダ（ZIP）を選択

3. スキルを有効化する
   - [Your Service] スキルをオンにする
   - MCP サーバーが接続済みであることを確認

4. テストする
   - 「[Your Service] で新しいプロジェクトを設定して」と話しかける
```

---

## Skills API でプログラマティックに使う

アプリケーションやエージェントにスキルを組み込む場合は API 経由で使います。

### Claude.ai vs API — どちらを使うか

| ユースケース | 推奨 |
|---|---|
| エンドユーザーが直接スキルを使う | Claude.ai / Claude Code |
| 開発中の手動テスト・反復 | Claude.ai / Claude Code |
| アプリケーションからプログラマティックに使う | API |
| 本番スケールでのデプロイ | API |
| 自動パイプライン・エージェントシステム | API |

### API の主要エンドポイント

```python
# スキルの一覧取得
GET /v1/skills

# Messages API でスキルを指定
POST /v1/messages
{
  "model": "claude-3-5-sonnet-20241022",
  "container": {
    "skills": ["your-skill-name"]
  },
  "messages": [...]
}
```

> ⚠️ Skills API を使うには **Code Execution Tool beta** が必要です。

`upload_via_api.py` でスキルの管理を試せます。

```powershell
# API キーが設定済みの場合
python chapter-04-distribution-and-sharing/upload_via_api.py `
  --zip-path dist/workflow-automation.zip
```

---

## スキルの説明文（ポジショニング）の書き方

PDF の「Positioning your skill」セクションで強調されているのは、**「機能」ではなく「成果」にフォーカスする**ことです。

```markdown
# ❌ Bad — 機能フォーカス
"The ProjectHub skill is a folder containing YAML frontmatter and
 Markdown instructions that calls our MCP server tools."

# ✅ Good — 成果フォーカス
"The ProjectHub skill enables teams to set up complete project workspaces
 in seconds — including pages, databases, and templates — instead of
 spending 30 minutes on manual setup."
```

### MCP + Skills の価値を伝える文章例

```markdown
"Our MCP server gives Claude access to your Linear projects.
 Our skills teach Claude your team's sprint planning workflow.
 Together, they enable AI-powered project management."
```

---

## 完成形サンプルを確認する

`sample-skill/` には配布用の完成形スキル（`meeting-notes-assistant`）があります。

```
sample-skill/
├── SKILL.md                         ← frontmatter + フル手順
├── scripts/extract_action_items.py  ← アクションアイテム抽出スクリプト
├── references/style-guide.md        ← 議事録スタイルガイド
└── assets/meeting-template.md       ← 議事録テンプレート
```

このスキルをバリデーターで確認してみましょう。

```powershell
python chapter-01-fundamentals/validate_skill.py `
  chapter-04-distribution-and-sharing/sample-skill
```

---

## まとめ

| 概念 | ポイント |
|------|---------|
| 配布フロー | フォルダを ZIP にして Claude.ai からアップロード |
| ZIP に含めないもの | README.md（スキルフォルダ内）・`__pycache__`・`.git` |
| GitHub 配布 | リポジトリルートに README、スキルフォルダ内には置かない |
| 組織デプロイ | 管理者が一括展開・自動更新できる（2025年12月〜） |
| API 利用 | `/v1/messages` の `container.skills` パラメータで指定 |
| 説明文の書き方 | 機能ではなく「成果」にフォーカスする |

次は **Chapter 05: Patterns & Troubleshooting** で実装パターンと問題解決を学びます。
