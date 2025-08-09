from langchain_core.messages import AIMessage
import time
import json
from tradingagents.i18n import get_prompt, current_language, current_language


def create_bear_researcher(llm, memory):
    def bear_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bear_history = investment_debate_state.get("bear_history", "")

        current_response = investment_debate_state.get("current_response", "")
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        curr_situation = f"{market_research_report}\n\n{sentiment_report}\n\n{news_report}\n\n{fundamentals_report}"
        past_memories = memory.get_memories(curr_situation, n_matches=2)

        past_memory_str = ""
        for i, rec in enumerate(past_memories, 1):
            past_memory_str += rec["recommendation"] + "\n\n"

        # 构建分析摘要
        analysis_summary = f"Market Research: {market_research_report[:500]}...\n"
        analysis_summary += f"Social Media Sentiment: {sentiment_report[:500]}...\n"
        analysis_summary += f"News Analysis: {news_report[:500]}...\n"
        analysis_summary += f"Fundamentals Analysis: {fundamentals_report[:500]}...\n"
        
        ticker = state.get("company_of_interest", "")
        current_date = state.get("trade_date", "")

        # 使用i18n模块获取提示
        prompt = get_prompt("bear_researcher", 
                           ticker=ticker, 
                           current_date=current_date,
                           analysis_summary=analysis_summary)

        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 强制设置提示为中文
            chinese_prompt = f"请用中文回答以下问题。分析对象: {ticker}, 日期: {current_date}\n\n" + prompt
            response = llm.invoke(chinese_prompt)
        else:
            # 英文环境下使用原始提示
            response = llm.invoke(prompt)

        # 根据当前语言设置前缀
        prefix = "空头研究员: " if current_language == "zh" else "Bear Analyst: "
        argument = f"{prefix}{response.content}"

        new_investment_debate_state = {
            "history": history + "\n" + argument,
            "bear_history": bear_history + "\n" + argument,
            "bull_history": investment_debate_state.get("bull_history", ""),
            "current_response": argument,
            "count": investment_debate_state["count"] + 1,
        }

        return {"investment_debate_state": new_investment_debate_state}

    return bear_node
