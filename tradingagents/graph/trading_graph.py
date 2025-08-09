# TradingAgents/graph/trading_graph.py

import os
from pathlib import Path
import json
from datetime import date
from typing import Dict, Any, Tuple, List, Optional

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.prebuilt import ToolNode

from tradingagents.agents import *
from tradingagents.config.default import DEFAULT_CONFIG
from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.agents.utils.agent_states import (
    AgentState,
    InvestDebateState,
    RiskDebateState,
)
from tradingagents.dataflows.interface import set_config
from tradingagents.i18n import set_language, current_language, translate_output

from .conditional_logic import ConditionalLogic
from .setup import GraphSetup
from .propagation import Propagator
from .reflection import Reflector
from .signal_processing import SignalProcessor


class TradingAgentsGraph:
    """Main class that orchestrates the trading agents framework."""

    def __init__(
        self,
        selected_analysts=["market", "social", "news", "fundamentals"],
        debug=False,
        config: Dict[str, Any] = None,
    ):
        """Initialize the trading agents graph and components.

        Args:
            selected_analysts: List of analyst types to include
            debug: Whether to run in debug mode
            config: Configuration dictionary. If None, uses default config
        """
        self.debug = debug
        self.config = config or DEFAULT_CONFIG

        # Update the interface's config
        set_config(self.config)

        # Create necessary directories
        os.makedirs(
            os.path.join(self.config["project_dir"], "tradingagents/dataflows/cache"),
            exist_ok=True,
        )

        # Initialize LLMs
        if self.config["llm_provider"].lower() == "openai" or self.config["llm_provider"] == "ollama" or self.config["llm_provider"] == "openrouter":
            self.deep_thinking_llm = ChatOpenAI(
                model=self.config["deep_think_llm"], 
                base_url=self.config["backend_url"],
                api_key=self.config["api_key"]
            )
            self.quick_thinking_llm = ChatOpenAI(
                model=self.config["quick_think_llm"], 
                base_url=self.config["backend_url"],
                api_key=self.config["api_key"]
            )
        elif self.config["llm_provider"].lower() == "anthropic":
            self.deep_thinking_llm = ChatAnthropic(
                model=self.config["deep_think_llm"], 
                base_url=self.config["backend_url"],
                api_key=self.config["api_key"]
            )
            self.quick_thinking_llm = ChatAnthropic(
                model=self.config["quick_think_llm"], 
                base_url=self.config["backend_url"],
                api_key=self.config["api_key"]
            )
        elif self.config["llm_provider"].lower() == "google":
            self.deep_thinking_llm = ChatGoogleGenerativeAI(
                model=self.config["deep_think_llm"],
                google_api_key=self.config["api_key"]
            )
            self.quick_thinking_llm = ChatGoogleGenerativeAI(
                model=self.config["quick_think_llm"],
                google_api_key=self.config["api_key"]
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config['llm_provider']}")
        
        self.toolkit = Toolkit(config=self.config)

        # Initialize memories
        self.bull_memory = FinancialSituationMemory("bull_memory", self.config)
        self.bear_memory = FinancialSituationMemory("bear_memory", self.config)
        self.trader_memory = FinancialSituationMemory("trader_memory", self.config)
        self.invest_judge_memory = FinancialSituationMemory(
            "invest_judge_memory", self.config
        )
        self.risk_manager_memory = FinancialSituationMemory(
            "risk_manager_memory", self.config
        )

        # 先初始化conditional_logic
        self.conditional_logic = ConditionalLogic()
        self.propagator = Propagator()
        self.reflector = Reflector(self.deep_thinking_llm)
        self.signal_processor = SignalProcessor(self.quick_thinking_llm)

        # 创建工具节点
        self.tool_nodes = self._create_tool_nodes()

        # Initialize helper classes
        self.graph_setup = GraphSetup(
            self.deep_thinking_llm,
            self.quick_thinking_llm,
            self.toolkit,
            self.tool_nodes,  # 使用已创建的工具节点
            self.bull_memory,
            self.bear_memory,
            self.trader_memory,
            self.invest_judge_memory,
            self.risk_manager_memory,
            self.conditional_logic,  # 添加conditional_logic参数
        )

        # Build the graph
        self.graph = self.graph_setup.setup_graph(selected_analysts)

        # Storage for state logging
        self.log_states_dict = {}
        self.curr_state = None
        self.ticker = None

        # Set default language
        self.language = self.config.get("language", "en")

    def _create_tool_nodes(self) -> Dict[str, ToolNode]:
        """Create tool nodes for different data sources."""
        return {
            "market": ToolNode(
                [
                    # Stock tools (online)
                    self.toolkit.get_YFin_data_online,
                    self.toolkit.get_stockstats_indicators_report_online,
                    # Stock tools (offline)
                    self.toolkit.get_YFin_data,
                    self.toolkit.get_stockstats_indicators_report,
                    # Crypto tools
                    self.toolkit.get_crypto_price_history,
                    self.toolkit.get_crypto_technical_analysis,
                    self.toolkit.get_crypto_market_analysis,
                ]
            ),
            "social": ToolNode(
                [
                    # Stock tools (online)
                    self.toolkit.get_stock_news_openai,
                    # Stock tools (offline)
                    self.toolkit.get_reddit_stock_info,
                    # Crypto tools
                    self.toolkit.get_crypto_news_analysis,
                    # 添加X平台KOL观点分析工具
                    self.toolkit.get_crypto_kol_insights,
                ]
            ),
            "news": ToolNode(
                [
                    # Stock tools (online)
                    self.toolkit.get_global_news_openai,
                    self.toolkit.get_google_news,
                    # Stock tools (offline)
                    self.toolkit.get_finnhub_news,
                    self.toolkit.get_reddit_news,
                    # Crypto tools
                    self.toolkit.get_crypto_news_analysis,
                ]
            ),
            "fundamentals": ToolNode(
                [
                    # Stock tools (online)
                    self.toolkit.get_fundamentals_openai,
                    # Stock tools (offline)
                    self.toolkit.get_finnhub_company_insider_sentiment,
                    self.toolkit.get_finnhub_company_insider_transactions,
                    self.toolkit.get_simfin_balance_sheet,
                    self.toolkit.get_simfin_cashflow,
                    self.toolkit.get_simfin_income_stmt,
                    # Crypto tools
                    self.toolkit.get_crypto_fundamentals_analysis,
                    self.toolkit.get_crypto_market_analysis,
                ]
            ),
        }

    def propagate(self, company_name, trade_date):
        """Run the trading agents graph for a company on a specific date."""
        import traceback

        try:
            self.ticker = company_name
            
            # Set language based on config
            language = self.config.get("language", "en")
            print(f"[DEBUG] Setting language in propagate to: {language}, current language before: {current_language}")
            set_language(language)
            print(f"[DEBUG] Language after set_language: {current_language}")

            # Initialize state
            init_agent_state = self.propagator.create_initial_state(
                company_name, trade_date
            )
            args = self.propagator.get_graph_args()

            # 添加键名兼容性处理
            if "ticker" not in init_agent_state and "company_of_interest" in init_agent_state:
                init_agent_state["ticker"] = init_agent_state["company_of_interest"]
                
            if "current_date" not in init_agent_state and "trade_date" in init_agent_state:
                init_agent_state["current_date"] = init_agent_state["trade_date"]
                
            print(f"[DEBUG] Initial state keys: {init_agent_state.keys()}")

            try:
                if self.debug:
                    # Debug mode with tracing
                    trace = []
                    for chunk in self.graph.stream(init_agent_state, **args):
                        if len(chunk["messages"]) == 0:
                            pass
                        else:
                            chunk["messages"][-1].pretty_print()
                            trace.append(chunk)

                    final_state = trace[-1]
                else:
                    # Standard mode without tracing
                    final_state = self.graph.invoke(init_agent_state, **args)
            except Exception as e:
                print(f"[ERROR] Graph execution failed: {str(e)}")
                print(traceback.format_exc())
                
                # 创建一个基本的最终状态，以便流程可以继续
                final_state = init_agent_state.copy()
                
                # 检查是否已经有研究团队的决策
                if "investment_debate_state" in init_agent_state and "judge_decision" in init_agent_state["investment_debate_state"]:
                    print(f"[DEBUG] 图执行中断，但研究团队已完成决策，继续处理")
                    final_state["investment_plan"] = init_agent_state["investment_debate_state"]["judge_decision"]
                else:
                    final_state["investment_plan"] = f"分析过程中出错: {str(e)}"
                
                # 确保基本报告字段存在
                for field in ["market_report", "sentiment_report", "news_report", "fundamentals_report"]:
                    if field not in final_state:
                        final_state[field] = f"分析过程中出错: {str(e)}"
                
                # 添加交易决策字段
                final_state.update({
                    "trader_investment_plan": f"无法生成交易计划，因为分析过程中出错: {str(e)}",
                    "final_trade_decision": f"由于技术错误，无法提供交易决策。请检查API连接并重试。错误: {str(e)}"
                })

            # 翻译最终结果（如果语言是中文）
            if language == "zh":
                print(f"[DEBUG] Translating final outputs to Chinese")
                try:
                    # 翻译各个报告内容
                    if "market_report" in final_state:
                        final_state["market_report"] = translate_output(final_state["market_report"], config=self.config)
                    
                    if "sentiment_report" in final_state:
                        final_state["sentiment_report"] = translate_output(final_state["sentiment_report"], config=self.config)
                        
                    if "news_report" in final_state:
                        final_state["news_report"] = translate_output(final_state["news_report"], config=self.config)
                        
                    if "fundamentals_report" in final_state:
                        final_state["fundamentals_report"] = translate_output(final_state["fundamentals_report"], config=self.config)
                        
                    if "investment_plan" in final_state:
                        final_state["investment_plan"] = translate_output(final_state["investment_plan"], config=self.config)
                        
                    if "trader_investment_plan" in final_state:
                        final_state["trader_investment_plan"] = translate_output(final_state["trader_investment_plan"], config=self.config)
                        
                    if "final_trade_decision" in final_state:
                        final_state["final_trade_decision"] = translate_output(final_state["final_trade_decision"], config=self.config)
                except Exception as e:
                    print(f"[ERROR] Translation failed: {str(e)}")
                    print(traceback.format_exc())

            # Store current state for reflection
            self.curr_state = final_state

            try:
                # Log state
                self._log_state(trade_date, final_state)
            except Exception as e:
                print(f"[ERROR] Failed to log state: {str(e)}")
                print(traceback.format_exc())

            # Return decision and processed signal
            return final_state
        except Exception as e:
            print(f"[ERROR] Propagate method failed: {str(e)}")
            print(traceback.format_exc())
            
            # 创建一个最小的错误状态
            error_state = {
                "company_of_interest": company_name,
                "trade_date": trade_date,
                "market_report": f"分析过程中出错: {str(e)}",
                "sentiment_report": f"分析过程中出错: {str(e)}",
                "news_report": f"分析过程中出错: {str(e)}",
                "fundamentals_report": f"分析过程中出错: {str(e)}",
                "investment_plan": f"无法生成投资计划，因为分析过程中出错: {str(e)}",
                "trader_investment_plan": f"无法生成交易计划，因为分析过程中出错: {str(e)}",
                "final_trade_decision": f"由于技术错误，无法提供交易决策。请检查API连接并重试。错误: {str(e)}"
            }
            
            return error_state

    def _log_state(self, trade_date, final_state):
        """Log the final state to a JSON file."""
        self.log_states_dict[str(trade_date)] = {
            "company_of_interest": final_state["company_of_interest"],
            "trade_date": final_state["trade_date"],
            "market_report": final_state["market_report"],
            "sentiment_report": final_state["sentiment_report"],
            "news_report": final_state["news_report"],
            "fundamentals_report": final_state["fundamentals_report"],
            "investment_debate_state": {
                "bull_history": final_state["investment_debate_state"]["bull_history"],
                "bear_history": final_state["investment_debate_state"]["bear_history"],
                "history": final_state["investment_debate_state"]["history"],
                "current_response": final_state["investment_debate_state"][
                    "current_response"
                ],
                "judge_decision": final_state["investment_debate_state"][
                    "judge_decision"
                ],
            },
            "trader_investment_decision": final_state["trader_investment_plan"],
            "risk_debate_state": {
                "risky_history": final_state["risk_debate_state"]["risky_history"],
                "safe_history": final_state["risk_debate_state"]["safe_history"],
                "neutral_history": final_state["risk_debate_state"]["neutral_history"],
                "history": final_state["risk_debate_state"]["history"],
                "judge_decision": final_state["risk_debate_state"]["judge_decision"],
            },
            "investment_plan": final_state["investment_plan"],
            "final_trade_decision": final_state["final_trade_decision"],
        }

        # Save to file
        directory = Path(f"eval_results/{self.ticker}/TradingAgentsStrategy_logs/")
        directory.mkdir(parents=True, exist_ok=True)

        with open(
            f"eval_results/{self.ticker}/TradingAgentsStrategy_logs/full_states_log_{trade_date}.json",
            "w",
        ) as f:
            json.dump(self.log_states_dict, f, indent=4)

    def reflect_and_remember(self, returns_losses):
        """Reflect on decisions and update memory based on returns."""
        self.reflector.reflect_bull_researcher(
            self.curr_state, returns_losses, self.bull_memory
        )
        self.reflector.reflect_bear_researcher(
            self.curr_state, returns_losses, self.bear_memory
        )
        self.reflector.reflect_trader(
            self.curr_state, returns_losses, self.trader_memory
        )
        self.reflector.reflect_invest_judge(
            self.curr_state, returns_losses, self.invest_judge_memory
        )
        self.reflector.reflect_risk_manager(
            self.curr_state, returns_losses, self.risk_manager_memory
        )

    def process_signal(self, full_signal):
        """Process a signal to extract the core decision."""
        return self.signal_processor.process_signal(full_signal)
