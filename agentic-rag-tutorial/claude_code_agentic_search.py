import os
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

MAX_FILES = 10        # 返すファイル数の上限
PREVIEW_LENGTH = 200  # CLAUDE.mdの冒頭を表示する文字数

# 検索対象から外すフォルダ
EXCLUDED_DIRS = (
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".mypy_cache", ".pytest_cache", "dist", "build", "coverage",
)

ALL_PATTERNS = ["*.py", "*.js", "*.ts", "*.jsx", "*.tsx"]

# CLAUDE.mdに書かれた技術と、検索するファイルの対応
TECH_PATTERNS = {
    "React": ["*.js", "*.ts", "*.jsx", "*.tsx"],
    "TypeScript": ["*.ts", "*.tsx"],
    "Node.js": ["*.js", "*.ts"],
    "Python": ["*.py"],
}


class ClaudeCodeAgenticSearch:
    def __init__(self, project_root: str):
        self.project_root = project_root

    def _read_claude_files(self) -> Tuple[Dict[str, str], List[str]]:
        """CLAUDE.mdを探して読み込み、{パス: 内容} とエラーの一覧を返す"""
        contents: Dict[str, str] = {}
        errors: List[str] = []
        walker = os.walk(self.project_root, onerror=lambda e: errors.append(str(e)))
        for root, dirs, files in walker:
            # os.walkは、dirsから除いたフォルダの中を探索しない
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
            for file in files:
                if file.upper() != "CLAUDE.MD":
                    continue
                path = os.path.join(root, file)
                try:
                    contents[path] = Path(path).read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as e:
                    errors.append(f"{path}: {e}")
        return contents, errors

    def search_claude_md(self, query: str) -> Dict:
        """CLAUDE.md検索"""
        contents, errors = self._read_claude_files()
        results = [
            {"file": path, "content_preview": content[:PREVIEW_LENGTH] + "..."}
            for path, content in contents.items()
            if query.lower() in content.lower()
        ]
        return {
            "query": query,
            "claude_md_results": results,
            "errors": errors,
            "search_strategy": "CLAUDE.md contextual search"
        }

    def _detect_technologies(self) -> Tuple[List[str], List[str]]:
        """CLAUDE.mdの全文から使用技術を判定する"""
        contents, errors = self._read_claude_files()
        text = "\n".join(contents.values())
        return [tech for tech in TECH_PATTERNS if tech in text], errors

    def _grep_files(self, query: str, patterns: List[str]) -> Tuple[List[str], List[str]]:
        """検索語を含むファイルとエラーの一覧を返す"""
        command = [
            "grep", "-r", "-l",
            *(f"--include={pattern}" for pattern in patterns),
            *(f"--exclude-dir={name}" for name in EXCLUDED_DIRS),
            "-e", query,  # 「-」で始まる検索語がオプションと解釈されるのを防ぐ
            "--", self.project_root,
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, errors="replace"
            )
        except (OSError, ValueError) as e:
            return [], [f"grepを実行できません: {e}"]
        # grepの終了コード: 0=一致あり、1=一致なし、2以上=エラー
        errors = []
        if result.returncode > 1:
            errors.append(result.stderr.strip() or "grepが失敗しました")
        return sorted(result.stdout.splitlines()), errors

    def search_code_with_context(self, query: str) -> Dict:
        """コンテキスト考慮コード検索"""
        # 1. CLAUDE.mdから使用技術を判定
        technologies, errors = self._detect_technologies()
        # 2. 使用技術に合わせて検索対象を絞る（判定できなければ全種類）
        patterns = list(dict.fromkeys(
            pattern for tech in technologies for pattern in TECH_PATTERNS[tech]
        )) or ALL_PATTERNS
        # 3. 検索
        files, grep_errors = self._grep_files(query, patterns)
        # 4. 絞り込んで見つからなければ、全種類で検索し直す
        if not files and not grep_errors and set(patterns) != set(ALL_PATTERNS):
            patterns = ALL_PATTERNS
            files, grep_errors = self._grep_files(query, patterns)
        return {
            "query": query,
            "technologies": technologies,
            "file_patterns": patterns,
            "matching_files": files[:MAX_FILES],
            "errors": errors + grep_errors,
            "search_strategy": "context-aware grep search"
        }


# 使用例
if __name__ == "__main__":
    # このファイルの1つ上のフォルダを、プロジェクト直下として検索する
    project_root = Path(__file__).resolve().parent.parent
    searcher = ClaudeCodeAgenticSearch(str(project_root))
    # CLAUDE.md検索
    claude_result = searcher.search_claude_md("コーディング規約")
    print("=== CLAUDE.md検索結果 ===")
    print(claude_result)
    # コンテキスト考慮検索
    code_result = searcher.search_code_with_context("function")
    print("\n=== コンテキスト考慮検索結果 ===")
    print(code_result)
