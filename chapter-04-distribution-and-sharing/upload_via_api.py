"""
Chapter 04 - upload_via_api.py
=================================
Anthropic Skills API を使ってスキルをプログラマティックに管理します。

前提条件:
  - .env に ANTHROPIC_API_KEY が設定されていること
  - Code Execution Tool beta へのアクセス権があること

使い方:
  # スキルの一覧表示
  python chapter-04-distribution-and-sharing/upload_via_api.py --list

  # ZIP をアップロード
  python chapter-04-distribution-and-sharing/upload_via_api.py --upload dist/workflow-automation.zip

  # スキルを使ってメッセージを送信
  python chapter-04-distribution-and-sharing/upload_via_api.py --run --skill-name sprint-planning-workflow

GitHub Copilot ヒント:
  このファイルを開いて Ctrl+I を押し、
  「スキルのバージョン管理機能を追加して」と入力してみよう。
"""

import sys
import os
import argparse
import json
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass


def get_client():
    """Anthropic クライアントを取得する"""
    try:
        import anthropic
    except ImportError:
        print("❌  anthropic パッケージが必要です: pip install anthropic")
        sys.exit(1)

    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key or api_key.startswith("sk-ant-your"):
        print("❌  ANTHROPIC_API_KEY が設定されていません。")
        print("   .env ファイルを確認してください。")
        sys.exit(1)

    return anthropic.Anthropic(api_key=api_key)


def list_skills():
    """登録済みのスキル一覧を表示する"""
    print("\n" + "="*60)
    print("  📋 登録済みスキル一覧")
    print("="*60)

    client = get_client()

    try:
        # Skills API エンドポイント（ベータ）
        response = client._client.get(
            "/v1/skills",
            headers={"anthropic-beta": "skills-2025-01"},
        )
        skills = response.json().get("skills", [])

        if not skills:
            print("\n  スキルが登録されていません。")
            print("  --upload オプションでスキルをアップロードしてください。")
            return

        print(f"\n  {'名前':<30} {'バージョン':<10} {'作成日':<20}")
        print(f"  {'─'*60}")
        for skill in skills:
            name = skill.get("name", "unknown")
            version = skill.get("metadata", {}).get("version", "-")
            created = skill.get("created_at", "-")[:10] if skill.get("created_at") else "-"
            print(f"  {name:<30} {version:<10} {created:<20}")

    except Exception as e:
        print(f"\n  ⚠️  Skills API へのアクセス中にエラーが発生しました: {e}")
        print()
        print("  注意: Skills API は Code Execution Tool beta が必要です。")
        print("  https://docs.anthropic.com/en/docs/build-with-claude/skills を確認してください。")


def upload_skill(zip_path: str):
    """ZIP ファイルをスキルとしてアップロードする"""
    path = Path(zip_path).resolve()

    if not path.exists():
        print(f"❌  ZIP ファイルが見つかりません: {path}")
        print("   先に package_skill.py を実行してください。")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  📤 スキルをアップロードしています...")
    print(f"  ファイル: {path}")
    print(f"{'='*60}")

    client = get_client()

    try:
        with open(path, "rb") as f:
            zip_data = f.read()

        # Skills API でのアップロード（ベータ）
        response = client._client.post(
            "/v1/skills",
            headers={
                "anthropic-beta": "skills-2025-01",
                "Content-Type": "application/octet-stream",
            },
            content=zip_data,
        )
        result = response.json()
        print(f"\n  ✅  アップロード成功！")
        print(f"     スキル名: {result.get('name')}")
        print(f"     ID: {result.get('id')}")

    except Exception as e:
        print(f"\n  ⚠️  アップロード中にエラーが発生しました: {e}")
        print()
        print("  Claude.ai から手動でアップロードすることもできます:")
        print("  Settings > Capabilities > Skills > Upload Skill")


def run_with_skill(skill_name: str, prompt: str = None):
    """
    指定したスキルを使って Claude にメッセージを送信する。
    container.skills パラメータを使用。
    """
    print(f"\n{'='*60}")
    print(f"  🤖 スキルを使って Claude と会話")
    print(f"  スキル: {skill_name}")
    print(f"{'='*60}")

    client = get_client()

    if not prompt:
        prompt = input("\n  Claude へのメッセージ: ").strip()
        if not prompt:
            prompt = "スプリント計画を手伝ってください"

    print(f"\n  ユーザー: {prompt}")
    print(f"  Claude: ", end="", flush=True)

    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            # Skills API: container.skills でスキルを指定
            extra_body={
                "container": {
                    "skills": [skill_name]
                },
                "betas": ["skills-2025-01"],
            }
        )
        reply = response.content[0].text
        print(reply)

    except Exception as e:
        print(f"\n  ⚠️  エラー: {e}")
        print()
        print("  Skills API は Code Execution Tool beta が必要です。")
        print("  Claude.ai で直接スキルを有効化してテストすることをお勧めします。")


def show_api_example():
    """Skills API の使い方のコード例を表示する"""
    print(f"\n{'='*60}")
    print(f"  📖 Skills API コード例")
    print(f"{'='*60}")

    example = '''
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

# スキルを使ってメッセージを送信
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    messages=[
        {"role": "user", "content": "スプリント計画を立てて"}
    ],
    max_tokens=1000,
    # container.skills でスキルを指定
    extra_body={
        "container": {
            "skills": ["sprint-planning-workflow"]
        },
        "betas": ["skills-2025-01"],
    }
)

print(response.content[0].text)
'''
    print(example)

    print("\n  参考ドキュメント:")
    print("  - Skills API Quickstart: https://docs.anthropic.com/en/docs/build-with-claude/skills/quickstart")
    print("  - Create Custom Skills: https://docs.anthropic.com/en/docs/build-with-claude/skills/create")
    print("  - Skills in Agent SDK: https://docs.anthropic.com/en/docs/build-with-claude/skills/agent-sdk")


def main():
    parser = argparse.ArgumentParser(description="Anthropic Skills API の操作")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="登録済みスキルの一覧表示")
    group.add_argument("--upload", metavar="ZIP_PATH", help="ZIP ファイルをアップロード")
    group.add_argument("--run", action="store_true", help="スキルを使って Claude と会話")
    group.add_argument("--example", action="store_true", help="API コード例を表示")

    parser.add_argument("--skill-name", default="sprint-planning-workflow",
                        help="--run で使用するスキル名")
    parser.add_argument("--prompt", help="--run で送信するメッセージ（省略時は入力を求められる）")

    args = parser.parse_args()

    if args.list:
        list_skills()
    elif args.upload:
        upload_skill(args.upload)
    elif args.run:
        run_with_skill(args.skill_name, args.prompt)
    elif args.example:
        show_api_example()


if __name__ == "__main__":
    main()
