from tradingagents.graph.analyst_execution import (
    build_analyst_execution_plan,
    build_langgraph_behaviours,
)
from tradingagents.telemetry import bind_langgraph, conversation_id, overmind_installed


def test_build_langgraph_behaviours_groups_analyst_tool_loops():
    plan = build_analyst_execution_plan(["market", "news"])
    behaviours = build_langgraph_behaviours(plan)

    assert behaviours["Market Analyst"] == "market-analysis"
    assert behaviours["tools_market"] == "market-analysis"
    assert behaviours["Msg Clear Market"] is None

    assert behaviours["News Analyst"] == "news-analysis"
    assert behaviours["tools_news"] == "news-analysis"

    assert behaviours["Bull Researcher"] == "investment-debate"
    assert behaviours["Bear Researcher"] == "investment-debate"
    assert behaviours["Portfolio Manager"] == "portfolio-decision"


def test_conversation_id_is_stable_for_same_run():
    sig = "analysts=market|debate=1|risk=1|asset=stock"
    assert conversation_id("NVDA", "2024-05-10", sig) == "NVDA:2024-05-10:" + sig


def test_bind_langgraph_noop_without_overmind(monkeypatch):
    monkeypatch.setattr("tradingagents.telemetry._OVERMIND_AVAILABLE", False)

    class Graph:
        nodes = {}

    graph = Graph()
    assert bind_langgraph(graph, behaviours={"A": "a"}) is graph


def test_overmind_extra_imports_when_installed():
    if not overmind_installed():
        return
    import overmind
    from overmind.integrations import langgraph

    assert hasattr(overmind, "init")
    assert hasattr(langgraph, "bind")
