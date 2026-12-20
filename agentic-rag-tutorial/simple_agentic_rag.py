from langgraph.graph import StateGraph, END
from typing import TypedDict, List
import glob
import subprocess
import re

MAX_ITERATIONS = 3  # 検索の最大回数
MIN_RESULTS = 3     # 十分とみなす件数
MAX_RESULTS = 5     # 保持する件数の上限


class AgentState(TypedDict):
    query: str
    search_results: List[str]
    iteration_count: int
    error: str
    final_answer: str


def build_grep_args(query: str, iteration: int) -> List[str]:
    """検索回数に応じて条件を広げる（1回目: 完全一致、2回目: 大文字小文字を無視、3回目: 単語ごと）"""
    options = ["-r", "-F", "--include=*.py"]
    if iteration >= 2:
        options.append("-i")
    patterns = (query.split() or [query]) if iteration >= 3 else [query]
    # -e を付け、「-」で始まる検索語がオプションと解釈されるのを防ぐ
    for pattern in patterns:
        options += ["-e", pattern]
    return ["grep", *options, "."]


def search_local_files(state: AgentState) -> dict:
    """ローカルファイル検索（grepベース）"""
    iteration = state["iteration_count"] + 1
    try:
        result = subprocess.run(
            build_grep_args(state["query"], iteration),
            capture_output=True,
            text=True,
            errors="replace"
        )
    except (OSError, ValueError) as e:
        return {"iteration_count": iteration, "error": f"grepを実行できません: {e}"}

    matches = [line for line in result.stdout.split("\n") if line.strip()]
    # grepの終了コード: 0=一致あり、1=一致なし、2以上=エラー
    # 一部のファイルだけ読めなかった場合は、見つかった結果を使う
    if result.returncode > 1 and not matches:
        return {"iteration_count": iteration, "error": result.stderr.strip() or "grepが失敗しました"}

    # これまでの結果を優先し、重複を除いて追加する
    merged = list(dict.fromkeys(state["search_results"] + matches))
    return {"iteration_count": iteration, "search_results": merged[:MAX_RESULTS]}


def should_continue(state: AgentState) -> str:
    """継続判定"""
    if state["error"] or state["iteration_count"] >= MAX_ITERATIONS:
        return "synthesize"
    if len(state["search_results"]) >= MIN_RESULTS:  # 十分な結果
        return "synthesize"
    return "search"  # 条件を広げて追加検索


def synthesize_answer(state: AgentState) -> dict:
    """回答統合（簡易版）"""
    results = state["search_results"]
    # 簡易統合ロジック
    if results:
        # 2件目以降も、下のテンプレートと同じ字下げにそろえる
        bullets = "\n        ".join(f"- {result}" for result in results[:3])
        return {"final_answer": f"""
        検索クエリ: {state["query"]}
        発見された関連情報:
        {bullets}
        検索戦略: grep検索によるローカルファイル調査
        反復回数: {state["iteration_count"]}
        """}
    if state["error"]:
        return {"final_answer": f"検索エラー: {state['error']}"}
    return {"final_answer": "関連情報が見つかりませんでした。"}


# グラフ構築
def create_simple_agentic_rag():
    workflow = StateGraph(AgentState)
    # ノード追加
    workflow.add_node("search", search_local_files)
    workflow.add_node("synthesize", synthesize_answer)
    # エントリポイント
    workflow.set_entry_point("search")
    # 条件分岐
    workflow.add_conditional_edges(
        "search",
        should_continue,
        {
            "search": "search",      # 追加検索
            "synthesize": "synthesize"  # 回答生成
        }
    )
    workflow.add_edge("synthesize", END)
    return workflow.compile()

# 実行例
def run_tutorial():
    app = create_simple_agentic_rag()
    initial_state = {
        "query": "def",
        # Python関数定義を検索
        "search_results": [],
        "iteration_count": 0,
        "error": "",
        "final_answer": ""
    }
    result = app.invoke(initial_state)
    print(result["final_answer"])

if __name__ == "__main__":
    run_tutorial()
