# Chapter 06: Next Steps — ここから先の発展学習

> 📖 **対応 PDF セクション**: Key takeaways / Next steps（pp. 28–33）

---

## 5章で学んだこと — 振り返り

このハンズオンでは、Anthropic の公式ガイド
**「The Complete Guide to Building Skills for Claude」** に沿って
Claude Skills の全体像を学びました。

### 各章の核心

| 章 | テーマ | 最重要の学び |
|---|---|---|
| 01 | **Fundamentals** | `SKILL.md` を中心としたフォルダ構造と YAML frontmatter の書き方 |
| 02 | **Planning & Design** | 3カテゴリの選択と description による正確なトリガー設計 |
| 03 | **Testing & Iteration** | 「動かないのはスキルか、MCP か、description か」を切り分けるテスト手法 |
| 04 | **Distribution** | ZIP ルール・GitHub 配布・Skills API による組織デプロイ |
| 05 | **Patterns** | 5パターン × トラブルシューティング完全版 |

---

## PDF の Key Takeaways（pp. 28–29）

> *"The most successful skills we've seen share three characteristics: they solve a specific, recurring problem; they have precise trigger descriptions; and they provide clear step-by-step instructions."*

公式ガイドが成功スキルに共通する **3つの特徴** として挙げているものです。

```
成功するスキルの3条件
─────────────────────────────────────────────
1. Specific & recurring   — 「繰り返し発生する特定の問題」を解く
2. Precise trigger        — description が正確にトリガー条件を記述している
3. Step-by-step           — Claude が迷わず実行できる明確な手順がある
─────────────────────────────────────────────
```

---

## 公式ガイドが推奨する「最初の一歩」

> *"Start with a skill that solves a problem you personally face every day. You'll be more motivated to iterate and improve it, and you'll have immediate feedback on whether it's working."*

PDF が推奨するアプローチは **「自分が毎日直面する問題」から始める** ことです。

```
❌ よくある失敗パターン
   "汎用的な AI アシスタントを作ろう"
   → トリガーが曖昧になり、品質が下がる

✅ 成功するアプローチ
   "毎週月曜の朝に手動でやっている XX 作業を自動化しよう"
   → 具体的 → description が書きやすい → テストしやすい → 改善しやすい
```

---

## 発展ステップ：スキルの成熟度モデル

以下は公式ガイド pp. 30–31 のロードマップを基にまとめた
スキル開発の成熟度レベルです。

### Level 1 — Personal Skill（個人利用）

```
目標: 自分の繰り返し作業を 1 つ自動化する
成果物: SKILL.md（+ 必要なら scripts/）
テスト: 自分で 10 回使って満足したら完成
```

**Level 1 チェックリスト:**
- [ ] `validate_skill.py` が全 PASS
- [ ] 5種類の異なるフレーズでトリガーされる
- [ ] 期待通りの出力が 3 回連続で得られる
- [ ] エラーケースで適切なメッセージが出る

---

### Level 2 — Team Skill（チーム配布）

```
目標: チームの共通ワークフローをスキル化して配布する
成果物: ZIP / GitHub リポジトリ
テスト: チームメンバー 3 名以上が「役に立つ」と評価
```

**Level 2 チェックリスト:**
- [ ] `package_skill.py` で ZIP 化して配布できる
- [ ] README（配布用・スキルの使い方説明）が存在する
- [ ] バージョン番号が `metadata.version` に記載されている
- [ ] 更新時の通知方法が決まっている

---

### Level 3 — Organizational Skill（組織デプロイ）

```
目標: 部門・全社レベルで Skills API 経由でデプロイする
成果物: CI/CD パイプライン + 監査ログ
テスト: 月次のパフォーマンスレビューを実施
```

**Level 3 チェックリスト:**
- [ ] `upload_via_api.py` を CI/CD（GitHub Actions など）に組み込み済み
- [ ] スキルのパフォーマンス指標を計測している
- [ ] セキュリティレビュー（機密情報の非包含）が完了
- [ ] 廃止・更新プロセスが文書化されている

---

## 発展トピック：PDF pp. 32–33

### Advanced Context Injection

スキルの `references/` フォルダを活用した高度な文脈注入テクニックです。

```
my-advanced-skill/
├── SKILL.md
└── references/
    ├── domain-rules.md       ← ドメイン固有のルール（毎回読み込まれる）
    ├── style-guide.md        ← 出力スタイルの定義
    ├── error-catalog.md      ← エラーパターンと対処法
    └── examples/
        ├── good-output.md    ← 良い出力例
        └── bad-output.md     ← 悪い出力例（アンチパターン）
```

`references/` のファイルは Claude のコンテキストウィンドウに注入されます。
ただしサイズが大きいほどコストと遅延が増えるため、**本当に必要な情報だけ** を置くことを推奨しています。

---

### Skills × GitHub Copilot のシナジー

このハンズオン自体が「GitHub Copilot で Claude Skills を書く」という構造になっています。
公式ガイドが示す組み合わせのメリットです。

| 作業 | Claude（スキル有効時） | GitHub Copilot |
|------|----------------------|----------------|
| SKILL.md の記述 | ドメイン知識を適用して生成 | Markdown 補完・スキーマ提案 |
| スクリプトの実装 | 仕様から雛形を生成 | コード補完・リファクタリング |
| テストケースの作成 | エッジケースを洗い出す | テストコードの補完 |
| トラブルシュート | 症状から原因を推定 | エラーメッセージの解析 |

---

## 次に作るべきスキルの候補

自分の業務を振り返って、以下の質問に答えてみてください。

```markdown
## マイスキル候補ワークシート

1. **毎週手動でやっていること**:
   → _______________________________________________

2. **「毎回同じことを聞かれる」業務**:
   → _______________________________________________

3. **チームで「なんとなくバラバラ」なフォーマット**:
   → _______________________________________________

4. **MCP ツールと組み合わせたいワークフロー**:
   → _______________________________________________
```

上記の答えを `chapter-02-planning-and-design/use_case_worksheet.md` に
記入してから SKILL.md を書き始めると、設計がスムーズになります。

---

## 全スクリプトのクイックリファレンス

```powershell
# ── Chapter 01: バリデーション ──────────────────────────────
python chapter-01-fundamentals/validate_skill.py <スキルフォルダ>

# ── Chapter 03: テスト ───────────────────────────────────────
# トリガーテスト（API 不要）
python chapter-03-testing-and-iteration/test_skill_trigger.py `
  --skill <スキルフォルダ> `
  --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json

# 機能テスト（API 使用 or ドライラン）
python chapter-03-testing-and-iteration/test_skill_function.py `
  --test-suite chapter-03-testing-and-iteration/test-suites/sample_test_cases.json

# ── Chapter 04: パッケージング ──────────────────────────────
python chapter-04-distribution-and-sharing/package_skill.py <スキルフォルダ>
python chapter-04-distribution-and-sharing/upload_via_api.py --list

# ── Chapter 05: 診断 ─────────────────────────────────────────
python chapter-05-patterns-and-troubleshooting/troubleshoot.py --skill <スキルフォルダ>

# ── Chapter 02: サンプルスクリプト ──────────────────────────
python chapter-02-planning-and-design/skill-templates/doc-asset-creation/scripts/generate_report.py --type weekly --period "2026-W11"
python chapter-02-planning-and-design/skill-templates/workflow-automation/scripts/setup_sprint.py --demo
```

---

## 参考リンク

| リソース | URL |
|---------|-----|
| Claude Skills 公式ドキュメント | https://www.anthropic.com/claude |
| Anthropic Cookbook（公式サンプル集） | https://github.com/anthropics/anthropic-cookbook |
| Model Context Protocol 仕様 | https://modelcontextprotocol.io |
| Claude API リファレンス | https://docs.anthropic.com/en/api/getting-started |
| GitHub Copilot ドキュメント | https://docs.github.com/en/copilot |

---

## まとめ

```
Skills = SKILL.md + description の精度 + 繰り返しテスト
```

最初から完璧なスキルを作ろうとしない。
PDF が一貫して伝えているメッセージは

> *"The best skills are the ones that get used and improved over time."*

**作って → テストして → 改善する** のサイクルを回し続けることが
最も重要です。

---

*📖 参考: The Complete Guide to Building Skills for Claude (Anthropic, 2026)*
