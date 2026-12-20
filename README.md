# TaskFlow

10〜50人規模の開発チームに向けた、タスク管理システムです。タスクの可視化不足と進捗管理の属人化を解消し、中小企業のテレワークの生産性を高めることを目指しています。

> [!NOTE]
> 現在は準備段階で、アプリケーションのコードはまだありません。このリポジトリにあるのは、[Claude Code](https://code.claude.com/docs) で開発を進めるための設定です。

## 技術スタック（予定）

| 分野 | 技術 |
|---|---|
| フロントエンド | React 18、TypeScript、Vite、Tailwind CSS |
| 状態管理 | TanStack Query（サーバー状態）、Zustand（グローバル状態） |
| バックエンド | Node.js、Express、PostgreSQL |
| テスト | Jest、Cypress |

技術の選定理由とコーディング規約は [CLAUDE.md](CLAUDE.md) にまとめています。

## リポジトリの内容

| ファイル | 役割 |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Claude Code 向けのプロジェクト概要、規約、禁止事項 |
| [AGENTS.md](AGENTS.md) | AI コーディングエージェント向けの共通の指示 |
| [.claude/agents/frontend.md](.claude/agents/frontend.md) | フロントエンド専門のサブエージェント |
| [.claude/hooks/user-prompt-submit.sh](.claude/hooks/user-prompt-submit.sh) | プロンプトに応じて関連ドキュメントを読み込むフック |
| [.claude/settings.json](.claude/settings.json) | フックの登録 |

## Claude Code で使う

[Claude Code](https://code.claude.com/docs) と、フックが使う [jq](https://jqlang.org/) が必要です。

```bash
git clone https://github.com/ftsujikawa/llm-claude.git
cd llm-claude
claude
```

プロンプトに「React」や「コンポーネント」などの語が含まれていると、フックが `frontend.md` の内容をコンテキストに追加します。フックはプロンプトを送信するたびに自動で実行されるため、使い始める前にスクリプトの内容を確認してください。

個人用の指示は `CLAUDE.local.md` に書けます。このファイルは git の管理対象外です。

## ライセンス

[MIT License](LICENSE)
