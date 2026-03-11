---
name: payment-compliance-processor
description: >
  Processes payments with built-in compliance checks including sanctions
  screening, jurisdiction validation, and risk assessment. Use when user
  says "process payment", "execute transaction", "approve payment",
  "payment compliance check", or "verify and process payment".
license: MIT
metadata:
  author: handson-sample
  version: 1.0.0
  category: mcp-enhancement
---

# Payment Compliance Processor

## Overview

**Pattern: Domain-Specific Intelligence**

ドメイン専門知識（コンプライアンスルール）をスキルに埋め込み、  
支払い処理の前に必ず規制チェックを実行します。  
コンプライアンスチェックは処理より必ず先に実行されます。

---

## CRITICAL: Compliance Before Action

**重要**: 以下のコンプライアンスチェックを完了するまで、  
絶対に支払い処理 MCP ツールを呼び出してはいけない。

---

## Step 1: Fetch Transaction Details

取引情報を取得・確認すること：

```
MCP tool: get_transaction_details
Parameters:
  - transaction_id: {取引ID}
Expected fields: amount, currency, sender, recipient, country
```

---

## Step 2: Compliance Checks（必須・省略不可）

### 2-1. Sanctions List Check（制裁リストチェック）

```
MCP tool: check_sanctions_list
Parameters:
  - name: {送金者名}
  - country: {国コード}
  - amount: {金額}
Expected output: { "sanctioned": false, "match_score": 0.0 }
```

**ルール**: `sanctioned: true` または `match_score > 0.7` の場合は **即時停止**

### 2-2. Jurisdiction Check（管轄確認）

以下の国・地域への送金は追加確認が必要：
- OFAC 制裁対象国（US Treasury リスト参照）
- EU 制裁リスト対象国

```
MCP tool: validate_jurisdiction
Parameters:
  - sender_country: {送金元国コード}
  - recipient_country: {送金先国コード}
  - currency: {通貨コード}
Expected output: { "allowed": true, "requires_review": false }
```

### 2-3. Risk Assessment（リスク評価）

```
MCP tool: assess_transaction_risk
Parameters:
  - amount: {金額}
  - transaction_type: {取引種別}
  - frequency: {同一アカウントの月間取引回数}
Expected output: { "risk_level": "low|medium|high", "score": 0-100 }
```

**ルール**:
- `risk_level: "low"` → そのまま処理へ
- `risk_level: "medium"` → ユーザーに確認を求めてから処理
- `risk_level: "high"` → 処理を停止、コンプライアンスチームへエスカレーション

---

## Step 3: Compliance Decision

すべてのチェック結果を評価すること：

| 条件 | アクション |
|------|-----------|
| すべてクリア | Step 4（処理）へ進む |
| 制裁リストヒット | 即時停止・ケース作成 |
| 管轄エラー | 停止・審査チームに転送 |
| 高リスク | 停止・コンプライアンスチームに転送 |
| 中リスク | ユーザー確認後に進む |

---

## Step 4: Process Payment（コンプライアンス通過後のみ）

```
MCP tool: execute_payment
Parameters:
  - transaction_id: {取引ID}
  - compliance_token: {Step 2-3 で取得したトークン}
```

---

## Step 5: Audit Trail（必須）

処理結果に関わらず、常に監査ログを記録すること：

```
MCP tool: create_audit_log
Parameters:
  - transaction_id: {取引ID}
  - compliance_checks: {実行したチェックの結果}
  - decision: "approved|rejected|escalated"
  - timestamp: {現在時刻}
  - processor: "payment-compliance-processor-skill"
```

---

## Escalation Procedure

コンプライアンス問題が発生した場合：

```
MCP tool: create_compliance_case
Parameters:
  - transaction_id: {取引ID}
  - issue_type: "sanctions|jurisdiction|high_risk"
  - details: {問題の詳細}
  - priority: "urgent|high|medium"
```

ユーザーに通知：
```
⚠️ この取引はコンプライアンス審査が必要です
ケース番号: {case_id}
担当チームが 24 時間以内に連絡いたします。
```

---

## Examples

### Example 1: 通常の低リスク取引

**User says:** "取引 TXN-001 を処理して"

**Actions:**
1. 取引詳細を取得
2. 制裁リストチェック → クリア
3. 管轄チェック → クリア
4. リスク評価 → low（スコア: 15）
5. 支払い処理実行
6. 監査ログ記録

**Result:** 処理完了・監査ログ記録済み

### Example 2: 高リスク取引

**User says:** "取引 TXN-999 を処理して（大口送金）"

**Actions:**
1. 取引詳細を取得
2. リスク評価 → high（スコア: 85）
3. 処理を停止
4. コンプライアンスケースを作成
5. 監査ログ記録

**Result:** 「コンプライアンス審査が必要です。ケース番号: CASE-xxx」
