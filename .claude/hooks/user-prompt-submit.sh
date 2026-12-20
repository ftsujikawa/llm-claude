#!/bin/bash
# UserPromptSubmit フック: プロンプトの内容に応じて関連ドキュメントをコンテキストに追加する
# 入力: 標準入力のJSON（.prompt） / 出力: 標準出力がコンテキストに追加される

if ! command -v jq >/dev/null; then
    echo "user-prompt-submit.sh: jq が必要です" >&2
    exit 1
fi

# 終了コード2はプロンプトをブロックするため、解析失敗時は1で終了する
PROMPT=$(jq -r '.prompt // empty') || exit 1
ROOT="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"

matches() {
    grep -qiE "$1" <<<"$PROMPT"
}

# 見出しとファイル内容を出力する（未作成のファイルはスキップ）
load() {
    local title="$1" file="$ROOT/$2"
    [ -f "$file" ] || return 0
    printf '\n## %s (%s)\n' "$title" "$2"
    cat "$file"
}

# フロントエンド関連
if matches 'react|component|hook|styled|frontend|コンポーネント|カスタムフック|スタイル|スタイリング|フロントエンド'; then
    load "Frontend specialist context" .claude/agents/frontend.md
    load "UI design patterns" docs/DESIGN-SYSTEM.md
fi

# バックエンド関連
if matches 'api|database|auth|backend|server|データベース|認証|認可|バックエンド|サーバ'; then
    load "Backend specialist context" .claude/agents/backend.md
    load "API documentation" docs/API-DESIGN.md
fi

# DevOps関連
if matches 'deploy|docker|aws|ci/cd|infrastructure|デプロイ|インフラ'; then
    load "DevOps specialist context" .claude/agents/devops.md
    load "Deployment procedures" docs/DEPLOYMENT.md
fi

# セキュリティ関連
if matches 'auth|password|token|security|vulnerability|認証|認可|パスワード|トークン|セキュリティ|脆弱性'; then
    load "Security context" docs/SECURITY.md
fi

exit 0
