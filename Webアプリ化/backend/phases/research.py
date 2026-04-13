"""
Phase 2: リサーチ
Tavily APIで5層リサーチを実行し、research.md を保存する
"""
from pathlib import Path


RESEARCH_LAYERS = [
    "YouTube {theme} 解説 専門家",
    "note {theme} 実践 事例",
    "{theme} 市場規模 トレンド 2025",
    "{theme} 読者 悩み 失敗 克服",
    "{theme} 競合分析 差別化",
]


def run_research(theme: str, tavily_api_key: str, out_dir: Path) -> str:
    """5層リサーチを実行してresearch.mdに保存、テキストを返す"""
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    if tavily_api_key:
        try:
            from tavily import TavilyClient
            client = TavilyClient(api_key=tavily_api_key)

            for layer_template in RESEARCH_LAYERS:
                query = layer_template.format(theme=theme)
                try:
                    resp = client.search(query, max_results=3, search_depth="basic")
                    for r in resp.get("results", []):
                        results.append(f"### {r.get('title', '')}\n{r.get('content', '')}\n")
                except Exception as e:
                    results.append(f"### 検索エラー: {query}\n{e}\n")
        except ImportError:
            results.append("tavily-python が未インストールのため、リサーチをスキップしました。\n")
    else:
        results.append(f"Tavily APIキー未設定のため、リサーチをスキップしました。テーマ: {theme}\n")

    research_text = f"# リサーチ結果: {theme}\n\n" + "\n".join(results)
    (out_dir / "research.md").write_text(research_text, encoding="utf-8")
    return research_text
