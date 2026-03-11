"""
scripts/validate_customer.py
customer-onboarding-workflow スキルのバリデーションスクリプト。
顧客情報の必須フィールドと形式をチェックします。

使い方:
  python scripts/validate_customer.py --name "田中太郎" --email "tanaka@example.com" --company "ABC株式会社"
"""

import sys
import re
import argparse


def validate_customer(name: str, email: str, company: str) -> tuple[bool, list[str]]:
    """顧客情報をバリデーションする。Returns: (is_valid, errors)"""
    errors = []

    if not name or not name.strip():
        errors.append("name が空です")

    if not email or "@" not in email:
        errors.append(f"email の形式が正しくありません: '{email}'")
    elif not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        errors.append(f"email の形式が正しくありません: '{email}'")

    if not company or not company.strip():
        errors.append("company が空です")

    return len(errors) == 0, errors


def main():
    parser = argparse.ArgumentParser(description="顧客情報のバリデーション")
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--company", required=True)
    args = parser.parse_args()

    is_valid, errors = validate_customer(args.name, args.email, args.company)

    if is_valid:
        print("VALID")
        sys.exit(0)
    else:
        print(f"INVALID: {', '.join(errors)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
