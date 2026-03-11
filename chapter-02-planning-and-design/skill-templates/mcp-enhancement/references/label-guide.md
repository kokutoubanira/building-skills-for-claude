# GitHub Issue ラベルガイド

このドキュメントは `github-issue-triage` スキルが参照するラベル定義です。

## Type ラベル

| ラベル | 色 | 説明 |
|--------|-----|------|
| `bug` | `#d73a4a` | 現在動作しているものが壊れている |
| `feature` | `#a2eeef` | 新しい機能の要求 |
| `question` | `#d876e3` | 使い方の質問 |
| `documentation` | `#0075ca` | ドキュメントの不備・改善 |
| `maintenance` | `#e4e669` | 技術的負債・リファクタリング |

## Priority ラベル

| ラベル | 色 | SLA |
|--------|-----|-----|
| `priority: critical` | `#b60205` | 24時間以内に対応 |
| `priority: high` | `#e11d48` | 今スプリント内に対応 |
| `priority: medium` | `#f97316` | 次スプリント候補 |
| `priority: low` | `#84cc16` | バックログに追加 |

## Status ラベル

| ラベル | 説明 |
|--------|------|
| `needs-triage` | まだトリアージされていない |
| `in-progress` | 作業中 |
| `blocked` | 別のイシュー・外部要因で止まっている |
| `wont-fix` | 対応しないと決定した |
