---
name: customer-onboarding-workflow
description: >
  End-to-end customer onboarding workflow that creates account, sets up
  payment, and sends welcome email in sequence. Use when user says
  "onboard new customer", "set up new account", "create customer account",
  or "register new user".
license: MIT
metadata:
  author: handson-sample
  version: 1.0.0
  category: workflow-automation
---

# Customer Onboarding Workflow

## Overview

**Pattern: Sequential Workflow Orchestration**

新規顧客のオンボーディングを決まった順序で実行します。  
各ステップにバリデーションゲートを設け、前のステップが成功した場合のみ次に進みます。

---

## Step 1: Validate Input

顧客情報を受け取り、必須フィールドを確認すること：

**必須フィールド:**
- 名前（name）: 空でないこと
- メールアドレス（email）: 有効な形式であること（@を含む）
- 会社名（company）: 空でないこと

```python
python scripts/validate_customer.py --name "{name}" --email "{email}" --company "{company}"
```

期待される出力: `VALID` または `INVALID: [理由]`

**Validation Gate**: INVALID の場合はここで停止してユーザーに修正を求めること。

---

## Step 2: Create Account

バリデーション通過後、アカウントを作成すること：

```
MCP tool: create_customer
Parameters:
  - name: {name}
  - email: {email}
  - company: {company}
Expected output: { "customer_id": "cust_xxx", "status": "created" }
```

**Validation Gate**: `customer_id` が返ってきた場合のみ次へ進むこと。  
失敗した場合: エラーメッセージをユーザーに伝え、手動確認を依頼する。

---

## Step 3: Setup Payment Method

アカウント作成後、支払い方法を設定すること：

```
MCP tool: setup_payment_method
Parameters:
  - customer_id: {Step 2 で取得した customer_id}
  - plan: "standard"  (デフォルト)
Expected output: { "payment_id": "pay_xxx", "verified": true }
```

**Validation Gate**: `verified: true` の場合のみ次へ進むこと。  
未確認の場合: ユーザーに支払い情報の確認を促す。

---

## Step 4: Create Subscription

```
MCP tool: create_subscription
Parameters:
  - customer_id: {Step 2 で取得した customer_id}
  - payment_id: {Step 3 で取得した payment_id}
  - plan_id: "standard_monthly"
Expected output: { "subscription_id": "sub_xxx", "status": "active" }
```

---

## Step 5: Send Welcome Email

```
MCP tool: send_email
Parameters:
  - to: {email}
  - template: "welcome_email"
  - variables:
      customer_name: {name}
      subscription_id: {Step 4 で取得した subscription_id}
```

---

## Step 6: Output Summary

全ステップ完了後、以下のサマリーを出力すること：

```
✅ オンボーディング完了

顧客: {name} ({company})
- アカウント ID: {customer_id}
- サブスクリプション ID: {subscription_id}
- ウェルカムメール送信済み: {email}

次のステップ: ダッシュボードへログイン → {login_url}
```

---

## Rollback Instructions

**Step 2 以降でエラーが発生した場合:**

```
MCP tool: cancel_customer_setup
Parameters:
  - customer_id: {作成済みの customer_id}
  - reason: "setup_failed"
```

ユーザーに状況を説明し、再試行の手順を案内すること。

---

## Examples

### Example 1: 正常なオンボーディング

**User says:** "田中太郎さん（ABC株式会社）をオンボーディングして、メールはtanaka@abc.co.jp"

**Actions:** Step 1〜6 を順番に実行

**Result:** オンボーディング完了サマリーを出力

### Example 2: バリデーションエラー

**User says:** "onboard new customer: name=John, email=invalid-email"

**Actions:** Step 1 でメール形式エラーを検出、ここで停止

**Result:** 「メールアドレスの形式が正しくありません。正しいアドレスを入力してください。」
