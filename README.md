# GitHub Copilot × Claude Skills ハンズオン

> 📖 参考資料: **The Complete Guide to Building Skills for Claude** (Anthropic, 2026)  
> このリポジトリは上記 PDF の内容に沿って章ごとに構成されています。

---

## このリポジトリについて

**Claude Skills** とは、`SKILL.md` を中心としたフォルダ構造で Claude に特定タスクの実行方法を教える仕組みです。

```
Skill = 繰り返し発生するワークフローを Claude に一度だけ教え、
        毎回の会話で自動的に活用されるようにする仕組み
```

各章の `README.md` は、PDF の対応セクションを読みながら手を動かせる **技術解説記事** として書かれています。コード・コマンド・実例・バリデーター結果を見ながら、スキルの作り方を一通り学べます。

---

## 章構成

| 章 | タイトル | PDF 対応セクション | 内容 |
|---|---|---|---|
| [Chapter 01](./chapter-01-fundamentals/README.md) | **Fundamentals** | pp. 3–6 | スキルとは・フォルダ構造・YAML frontmatter・Progressive Disclosure |
| [Chapter 02](./chapter-02-planning-and-design/README.md) | **Planning & Design** | pp. 7–13 | ユースケース定義・3カテゴリ・SKILL.md の書き方・成功基準 |
| [Chapter 03](./chapter-03-testing-and-iteration/README.md) | **Testing & Iteration** | pp. 14–17 | トリガーテスト・機能テスト・改善サイクル |
| [Chapter 04](./chapter-04-distribution-and-sharing/README.md) | **Distribution & Sharing** | pp. 18–20 | ZIP化・GitHub配布・Skills API・組織デプロイ |
| [Chapter 05](./chapter-05-patterns-and-troubleshooting/README.md) | **Patterns & Troubleshooting** | pp. 21–27 | 5つの実装パターン・トラブルシューティング完全版 |
| [Chapter 06](./chapter-06-next-steps/README.md) | **Next Steps** | pp. 28–33 | 成熟度モデル・発展トピック・スクリプトリファレンス |

---

## 前提条件

- **VS Code** + **GitHub Copilot 拡張機能**
- **Claude.ai** アカウント（Skills 機能が有効なプラン）
- **Python 3.10+**（テストスクリプト用）
- **Git**（Chapter 04 の配布演習用）

---

## セットアップ

```powershell
# 1. Python 仮想環境の作成（テストスクリプト用）
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install anthropic python-dotenv pyyaml

# 2. 環境変数の設定（API を使う場合）
Copy-Item .env.example .env
# .env を編集して ANTHROPIC_API_KEY を設定
```

---

## 各章を読む前に

各章の `README.md` は次の流れで書かれています。

1. **公式ガイドの引用** — PDF の該当セクションをそのまま引用し、何が書かれているかを確認する
2. **図解・表** — 構造や比較を視覚的に整理する
3. **コード例** — 実際のコマンドや SKILL.md のサンプルを示す
4. **動かしてみる** — このリポジトリのファイルを使って実際に手を動かす
5. **まとめ** — 章の要点を表でまとめる

---

## 主なスクリプト

| スクリプト | 使い方 |
|-----------|--------|
| `chapter-01-fundamentals/validate_skill.py` | スキルフォルダの構造・frontmatter を検証する |
| `chapter-03-testing-and-iteration/test_skill_trigger.py` | スキルのトリガーテストを実行する |
| `chapter-03-testing-and-iteration/test_skill_function.py` | 機能テストを実行する（API or ドライラン） |
| `chapter-04-distribution-and-sharing/package_skill.py` | スキルを ZIP にパッケージ化する |
| `chapter-04-distribution-and-sharing/upload_via_api.py` | Skills API 経由でスキルを管理する |
| `chapter-05-patterns-and-troubleshooting/troubleshoot.py` | スキルの問題を自動診断する |

```powershell
# どのスクリプトも --help で使い方を確認できる
python chapter-01-fundamentals/validate_skill.py --help
```

---

## 全体ディレクトリ構造

```
Building Skills/
├── README.md
├── .env.example
├── chapter-01-fundamentals/
│   ├── README.md                ← Chapter 01 解説記事
│   ├── validate_skill.py        ← スキル構造の検証スクリプト
│   └── my-first-skill/
│       └── SKILL.md             ← 最初に作るスキルのテンプレート
├── chapter-02-planning-and-design/
│   ├── README.md                ← Chapter 02 解説記事
│   ├── use_case_worksheet.md    ← ユースケース設計シート
│   └── skill-templates/
│       ├── doc-asset-creation/  ← カテゴリ1 サンプルスキル
│       ├── workflow-automation/ ← カテゴリ2 サンプルスキル
│       └── mcp-enhancement/     ← カテゴリ3 サンプルスキル
├── chapter-03-testing-and-iteration/
│   ├── README.md                ← Chapter 03 解説記事
│   ├── test_skill_trigger.py    ← トリガーテスト
│   ├── test_skill_function.py   ← 機能テスト
│   └── test-suites/
│       └── sample_test_cases.json
├── chapter-04-distribution-and-sharing/
│   ├── README.md                ← Chapter 04 解説記事
│   ├── package_skill.py         ← スキルを ZIP 化するスクリプト
│   ├── upload_via_api.py        ← API 経由でのアップロード
│   └── sample-skill/            ← 配布用スキル完成形サンプル
│       ├── SKILL.md
│       ├── scripts/
│       ├── references/
│       └── assets/
├── chapter-05-patterns-and-troubleshooting/
│   ├── README.md                ← Chapter 05 解説記事
│   ├── troubleshoot.py          ← 自動診断スクリプト
│   └── skill-examples/
│       ├── 01-sequential-workflow/
│       ├── 02-multi-mcp-coordination/
│       ├── 03-iterative-refinement/
│       ├── 04-context-aware-tool-selection/
│       └── 05-domain-specific-intelligence/
└── chapter-06-next-steps/
    └── README.md                ← まとめ・発展学習・スクリプトリファレンス
```
