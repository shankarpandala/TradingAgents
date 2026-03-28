"""India-specific TradingAgentsGraph.

Extends the base TradingAgentsGraph to use India-aware analyst agents,
India news sources, and India market context for risk management.
"""

import os
from typing import Dict, Any, List, Optional

from langgraph.graph import END, StateGraph, START
from langgraph.prebuilt import ToolNode

from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.graph.setup import GraphSetup
from tradingagents.graph.conditional_logic import ConditionalLogic
from tradingagents.graph.propagation import Propagator
from tradingagents.graph.reflection import Reflector
from tradingagents.graph.signal_processing import SignalProcessor

from tradingagents.agents import (
    create_msg_delete,
    create_bull_researcher,
    create_bear_researcher,
    create_research_manager,
    create_trader,
    create_aggressive_debator,
    create_conservative_debator,
    create_neutral_debator,
    create_portfolio_manager,
)
from tradingagents.agents.utils.agent_states import AgentState
from tradingagents.agents.utils.memory import FinancialSituationMemory

from tradingagents.llm_clients import create_llm_client
from tradingagents.dataflows.config import set_config

from tradingagents.india.config import get_india_config
from tradingagents.india.analysts import (
    create_india_market_analyst,
    create_india_news_analyst,
    create_india_fundamentals_analyst,
    create_india_social_media_analyst,
)

from tradingagents.agents.utils.agent_utils import (
    get_stock_data,
    get_indicators,
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
    get_news,
    get_insider_transactions,
    get_global_news,
)


class IndiaGraphSetup(GraphSetup):
    """Graph setup that uses India-specific analyst agents."""

    def setup_graph(
        self, selected_analysts=["market", "social", "news", "fundamentals"]
    ):
        """Set up graph with India-specific analyst nodes."""
        if len(selected_analysts) == 0:
            raise ValueError("Trading Agents Graph Setup Error: no analysts selected!")

        # India-specific analyst factory mapping
        india_analyst_factories = {
            "market": create_india_market_analyst,
            "social": create_india_social_media_analyst,
            "news": create_india_news_analyst,
            "fundamentals": create_india_fundamentals_analyst,
        }

        analyst_nodes = {}
        delete_nodes = {}
        tool_nodes = {}

        for analyst_type in selected_analysts:
            factory = india_analyst_factories.get(analyst_type)
            if factory:
                analyst_nodes[analyst_type] = factory(self.quick_thinking_llm)
            delete_nodes[analyst_type] = create_msg_delete()
            tool_nodes[analyst_type] = self.tool_nodes[analyst_type]

        # Create researcher and manager nodes (same as base)
        bull_researcher_node = create_bull_researcher(
            self.quick_thinking_llm, self.bull_memory
        )
        bear_researcher_node = create_bear_researcher(
            self.quick_thinking_llm, self.bear_memory
        )
        research_manager_node = create_research_manager(
            self.deep_thinking_llm, self.invest_judge_memory
        )
        trader_node = create_trader(self.quick_thinking_llm, self.trader_memory)

        aggressive_analyst = create_aggressive_debator(self.quick_thinking_llm)
        neutral_analyst = create_neutral_debator(self.quick_thinking_llm)
        conservative_analyst = create_conservative_debator(self.quick_thinking_llm)
        portfolio_manager_node = create_portfolio_manager(
            self.deep_thinking_llm, self.portfolio_manager_memory
        )

        workflow = StateGraph(AgentState)

        for analyst_type, node in analyst_nodes.items():
            workflow.add_node(f"{analyst_type.capitalize()} Analyst", node)
            workflow.add_node(
                f"Msg Clear {analyst_type.capitalize()}", delete_nodes[analyst_type]
            )
            workflow.add_node(f"tools_{analyst_type}", tool_nodes[analyst_type])

        workflow.add_node("Bull Researcher", bull_researcher_node)
        workflow.add_node("Bear Researcher", bear_researcher_node)
        workflow.add_node("Research Manager", research_manager_node)
        workflow.add_node("Trader", trader_node)
        workflow.add_node("Aggressive Analyst", aggressive_analyst)
        workflow.add_node("Neutral Analyst", neutral_analyst)
        workflow.add_node("Conservative Analyst", conservative_analyst)
        workflow.add_node("Portfolio Manager", portfolio_manager_node)

        first_analyst = selected_analysts[0]
        workflow.add_edge(START, f"{first_analyst.capitalize()} Analyst")

        for i, analyst_type in enumerate(selected_analysts):
            current_analyst = f"{analyst_type.capitalize()} Analyst"
            current_tools = f"tools_{analyst_type}"
            current_clear = f"Msg Clear {analyst_type.capitalize()}"

            workflow.add_conditional_edges(
                current_analyst,
                getattr(self.conditional_logic, f"should_continue_{analyst_type}"),
                [current_tools, current_clear],
            )
            workflow.add_edge(current_tools, current_analyst)

            if i < len(selected_analysts) - 1:
                next_analyst = f"{selected_analysts[i+1].capitalize()} Analyst"
                workflow.add_edge(current_clear, next_analyst)
            else:
                workflow.add_edge(current_clear, "Bull Researcher")

        workflow.add_conditional_edges(
            "Bull Researcher",
            self.conditional_logic.should_continue_debate,
            {"Bear Researcher": "Bear Researcher", "Research Manager": "Research Manager"},
        )
        workflow.add_conditional_edges(
            "Bear Researcher",
            self.conditional_logic.should_continue_debate,
            {"Bull Researcher": "Bull Researcher", "Research Manager": "Research Manager"},
        )
        workflow.add_edge("Research Manager", "Trader")
        workflow.add_edge("Trader", "Aggressive Analyst")
        workflow.add_conditional_edges(
            "Aggressive Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {"Conservative Analyst": "Conservative Analyst", "Portfolio Manager": "Portfolio Manager"},
        )
        workflow.add_conditional_edges(
            "Conservative Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {"Neutral Analyst": "Neutral Analyst", "Portfolio Manager": "Portfolio Manager"},
        )
        workflow.add_conditional_edges(
            "Neutral Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {"Aggressive Analyst": "Aggressive Analyst", "Portfolio Manager": "Portfolio Manager"},
        )

        workflow.add_edge("Portfolio Manager", END)

        return workflow.compile()


class IndiaTradingAgentsGraph(TradingAgentsGraph):
    """TradingAgentsGraph configured for Indian equity markets.

    Automatically uses:
    - India-specific analyst agents (with NSE/BSE, RBI, SEBI context)
    - India news data provider for macro news
    - India market configuration (INR, IST, T+1 settlement)

    Usage:
        from tradingagents.india.trading_graph import IndiaTradingAgentsGraph

        ta = IndiaTradingAgentsGraph(debug=True)
        _, decision = ta.propagate("RELIANCE.NS", "2024-05-10")
        print(decision)
    """

    def __init__(
        self,
        selected_analysts=["market", "social", "news", "fundamentals"],
        debug=False,
        config: Dict[str, Any] = None,
        callbacks: Optional[List] = None,
    ):
        # Use India config by default
        if config is None:
            config = get_india_config()
        elif config.get("market_preset") != "india":
            config = get_india_config(config)

        self.debug = debug
        self.config = config
        self.callbacks = callbacks or []

        set_config(self.config)

        os.makedirs(
            os.path.join(self.config["project_dir"], "dataflows/data_cache"),
            exist_ok=True,
        )

        llm_kwargs = self._get_provider_kwargs()
        if self.callbacks:
            llm_kwargs["callbacks"] = self.callbacks

        deep_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["deep_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        )
        quick_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["quick_think_llm"],
            base_url=self.config.get("backend_url"),
            **llm_kwargs,
        )

        self.deep_thinking_llm = deep_client.get_llm()
        self.quick_thinking_llm = quick_client.get_llm()

        self.bull_memory = FinancialSituationMemory("bull_memory_india", self.config)
        self.bear_memory = FinancialSituationMemory("bear_memory_india", self.config)
        self.trader_memory = FinancialSituationMemory("trader_memory_india", self.config)
        self.invest_judge_memory = FinancialSituationMemory("invest_judge_memory_india", self.config)
        self.portfolio_manager_memory = FinancialSituationMemory("portfolio_manager_memory_india", self.config)

        self.tool_nodes = self._create_tool_nodes()

        self.conditional_logic = ConditionalLogic(
            max_debate_rounds=self.config["max_debate_rounds"],
            max_risk_discuss_rounds=self.config["max_risk_discuss_rounds"],
        )

        # Use India-specific graph setup
        self.graph_setup = IndiaGraphSetup(
            self.quick_thinking_llm,
            self.deep_thinking_llm,
            self.tool_nodes,
            self.bull_memory,
            self.bear_memory,
            self.trader_memory,
            self.invest_judge_memory,
            self.portfolio_manager_memory,
            self.conditional_logic,
        )

        self.propagator = Propagator()
        self.reflector = Reflector(self.quick_thinking_llm)
        self.signal_processor = SignalProcessor(self.quick_thinking_llm)

        self.curr_state = None
        self.ticker = None
        self.log_states_dict = {}

        self.graph = self.graph_setup.setup_graph(selected_analysts)

    def ensure_india_ticker(self, ticker: str) -> str:
        """Ensure ticker has Indian exchange suffix.

        If no suffix is present, appends .NS (NSE) by default.
        """
        if "." not in ticker:
            default_suffix = self.config.get("default_exchange_suffix", ".NS")
            return f"{ticker}{default_suffix}"
        return ticker

    def propagate(self, company_name, trade_date):
        """Run the trading agents graph for an Indian company.

        Automatically appends exchange suffix if not present.
        """
        company_name = self.ensure_india_ticker(company_name)
        return super().propagate(company_name, trade_date)
