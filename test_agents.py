#!/usr/bin/env python3
"""
测试交易员和投资组合经理功能
"""

import os
import sys
from langchain_openai import ChatOpenAI
from tradingagents.agents.trader.trader import create_trader
from tradingagents.agents.managers.portfolio_manager import create_portfolio_manager
from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.i18n import set_language, current_language

def test_agents():
    """测试交易员和投资组合经理功能"""
    # 设置语言
    set_language("zh")
    print(f"当前语言: {current_language}")
    
    # 创建配置
    config = {
        "api_key": "sk-i6ZFq8bcv5YEBmwq778f0e7d3fB74c8997E0E321F4855408",
        "backend_url": "https://api.laozhang.ai/v1"
    }
    
    # 创建LLM
    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0.7,
        api_key=config["api_key"],
        base_url=config["backend_url"]
    )
    
    # 创建记忆 - 修复初始化参数
    memory_config = {
        "collection_name": "test_memory",
        "api_key": config["api_key"],
        "backend_url": config["backend_url"]
    }
    
    # 简化测试 - 不使用内存
    memory = None
    
    # 创建交易员
    trader = create_trader(llm, memory)
    
    # 创建投资组合经理
    portfolio_manager = create_portfolio_manager(llm, memory)
    
    # 测试数据
    test_state = {
        "company_of_interest": "BTC",
        "trade_date": "2025-08-08",
        "market_report": "比特币目前处于上升趋势，价格已突破65,000美元关键阻力位。50日移动平均线位于200日移动平均线上方，形成黄金交叉，这通常是强烈的看涨信号。",
        "sentiment_report": "社交媒体情绪总体积极，投资者对比特币的长期前景保持乐观。Reddit和Twitter上的讨论量增加了15%。",
        "news_report": "最近的监管消息对加密市场有利，机构投资者继续增加比特币持仓。",
        "fundamentals_report": "比特币网络基本面强劲，活跃地址数量增长，哈希率创历史新高，表明网络安全性提高。",
        "investment_plan": "基于当前的技术分析和基本面，建议采取适度看涨策略。在当前价格区间可以考虑增加比特币持仓，设置在62,000美元的止损位。"
    }
    
    # 测试交易员
    print("\n===== 测试交易员 =====")
    try:
        trader_result = trader(test_state)
        print(f"交易员结果: {trader_result}")
        
        # 更新状态
        test_state.update(trader_result)
        
        # 添加风险辩论状态（模拟）
        test_state["risk_debate_state"] = {
            "history": "风险辩论历史...",
            "judge_decision": "经过风险评估，我们认为当前的交易计划风险适中，但建议将止损位提高到63,000美元以减少下行风险。"
        }
        
        # 测试投资组合经理
        print("\n===== 测试投资组合经理 =====")
        portfolio_result = portfolio_manager(test_state)
        print(f"投资组合经理结果: {portfolio_result}")
        
        print("\n测试完成！")
    except Exception as e:
        print(f"测试失败: {str(e)}")
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    test_agents() 