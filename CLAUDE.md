# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 現在の状態

- TaskFlow 本体のコードは未作成。ビルド・lint・テストのコマンドはまだ存在しない（`package.json` 追加時にここへ記載）
- `agentic-rag-tutorial/` と `src/` は Python の学習用コードで、TaskFlow 本体ではない。以下の技術スタックとコーディング規約（camelCase など）は適用しない
- `agentic-rag-tutorial/simple_agentic_rag.py` は `langgraph` が必要で、カレントディレクトリ以下を検索する。`.venv` を検索しないよう、このフォルダ内で実行する: `cd agentic-rag-tutorial && python simple_agentic_rag.py`（`.venv` を有効化しておく）
- `agentic-rag-tutorial/claude_code_agentic_search.py` は標準ライブラリのみで動き、`CLAUDE.md` の全文に含まれる技術名（React、TypeScript、Node.js、Python）で検索対象を決める
- `.claude/agents/` にあるのは `frontend.md` のみ。`backend.md`、`devops.md`、`docs/` は未作成
- `.claude/hooks/user-prompt-submit.sh` はプロンプト内のキーワードに応じて `.claude/agents/` と `docs/` の関連ファイルをコンテキストに追加する（`.claude/settings.json` で登録、`jq` が必要、未作成のファイルはスキップ）

## プロジェクト概要

製品名: TaskFlow
目的: チーム向けタスク管理システムによる、中小企業のテレワーク生産性向上
対象ユーザー: 10-50人規模の開発チーム
解決する課題: タスクの可視化不足、進捗管理の属人化
成功指標: MAU 500人、チーム生産性20%向上

## 技術スタック

### フロントエンド
- React 18: Concurrent Features活用予定
- TypeScript: 型安全性、チーム拡大対応
- Vite: CRA代替、高速ビルド
- TanStack Query: サーバー状態管理（Redux不使用理由: 複雑性過剰）
- Tailwind CSS: スタイリング（MUI不使用）
- Zustand: グローバル状態管理

### バックエンド（予定）
- Node.js / Express / PostgreSQL

### テスト（予定）
- Jest / Cypress

### 選択しなかった技術と理由
- Vue.js: チームのReact経験を活用
- GraphQL: REST APIで十分、複雑性回避
- MUI: デザイン要件により、Tailwind CSS選択

## サブエージェント構成

### フロントエンド専門
- 責任範囲: React, TypeScript, UI/UX
- 専門知識: `.claude/agents/frontend.md`
- 起動条件: React, component, styled, hooks関連のクエリ

## コーディング規約

### 命名規則
- 変数・関数: camelCase
- 定数: UPPER_SNAKE_CASE  
- コンポーネント: PascalCase
- ファイル: kebab-case（TypeScript除く）

### コンポーネント設計
- 1ファイル1コンポーネント原則
- props型定義必須（Propsサフィックス）
- export defaultよりnamed export推奨

### 状態管理
- ローカル状態: useState
- サーバー状態: TanStack Query
- グローバル状態: Zustand（Contextは性能懸念）

## やってはいけないこと

### セキュリティ
- JWTをlocalStorageに保存禁止 → httpOnly Cookie使用
- APIキーのフロントエンド埋め込み禁止
- SQLクエリの文字列結合禁止 → prepared statement必須

### パフォーマンス  
- useEffectでの無限ループ（dependency配列忘れ）
- 大量データのmap処理でのkey={index}使用
- 画像最適化なしの表示（遅延読み込み・適切なサイズ/形式を使用）

### アーキテクチャ
- 直接的なDOM操作（React外での要素操作）
- サービス間の循環依存
- 例外処理なしのasync/await

### 運用
- productionブランチへの直接push
- マイグレーション実行前のバックアップ取得忘れ
- 障害時のログ確認なしでのロールバック
