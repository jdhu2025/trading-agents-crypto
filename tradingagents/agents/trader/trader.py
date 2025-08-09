import functools
import time
import json
from tradingagents.i18n import get_prompt, current_language


def create_trader(llm, memory):
    def trader_node(state, name="Trader"):
        print(f"[DEBUG] Trader节点开始执行，接收到的状态包含以下键: {list(state.keys())}")
        
        company_name = state["company_of_interest"]
        
        # 检查investment_plan是否存在
        if "investment_plan" not in state:
            print(f"[ERROR] Trader节点没有接收到investment_plan，这可能表明Research Manager没有正确完成")
            # 尝试从investment_debate_state中获取
            if "investment_debate_state" in state and "judge_decision" in state["investment_debate_state"]:
                print(f"[DEBUG] 从investment_debate_state中恢复investment_plan")
                investment_plan = state["investment_debate_state"]["judge_decision"]
            else:
                print(f"[ERROR] 无法恢复investment_plan，使用默认值")
                investment_plan = "无法获取研究团队决策，请检查系统日志。"
        else:
            investment_plan = state["investment_plan"]
            print(f"[DEBUG] Trader成功接收到investment_plan，长度: {len(investment_plan)}")
        
        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        curr_situation = f"{market_research_report}\n\n{sentiment_report}\n\n{news_report}\n\n{fundamentals_report}"
        
        # 处理内存为None的情况
        past_memory_str = ""
        if memory:
            past_memories = memory.get_memories(curr_situation, n_matches=2)
            if past_memories:
                for i, rec in enumerate(past_memories, 1):
                    past_memory_str += rec["recommendation"] + "\n\n"
            else:
                past_memory_str = "No past memories found."
        else:
            past_memory_str = "Memory not available."

        # 使用i18n模块获取提示
        ticker = state.get("company_of_interest", "")
        current_date = state.get("trade_date", "")
        
        context = {
            "role": "user",
            "content": f"Based on a comprehensive analysis by a team of analysts, here is an investment plan tailored for {company_name}. This plan incorporates insights from current technical market trends, macroeconomic indicators, and social media sentiment. Use this plan as a foundation for evaluating your next trading decision.\n\nProposed Investment Plan: {investment_plan}\n\nLeverage these insights to make an informed and strategic decision.",
        }

        messages = [
            {
                "role": "system",
                "content": get_prompt("trader", investment_plan=investment_plan, current_date=current_date)
            },
            context,
        ]

        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 强制设置提示为中文
            messages.insert(0, {
                "role": "system",
                "content": "请用中文回答以下问题，生成中文交易计划。"
            })
            
        # 添加中文系统消息
        if current_language == "zh":
            chinese_system_msg = {"role": "system", "content": "请用中文回答以下问题，输出中文内容。"}
            # 检查是否已有系统消息
            has_system = False
            for msg in messages:
                if msg.get("role") == "system":
                    has_system = True
                    # 修改现有系统消息
                    msg["content"] = "请用中文回答以下问题，输出中文内容。\n" + msg["content"]
                    break
            
            # 如果没有系统消息，添加一个
            if not has_system:
                messages.insert(0, chinese_system_msg)
        
        print(f"[DEBUG] Trader节点调用LLM生成交易计划")
        result = llm.invoke(messages)

        # Extract recommendation from result
        recommendation = result.content
        print(f"[DEBUG] Trader节点生成交易计划成功，长度: {len(recommendation)}")

        # Update memory with new recommendation
        if memory:
            memory.add_situations([(curr_situation, recommendation)])

        print(f"[DEBUG] Trader节点执行完成，返回trader_investment_plan")
        return {"trader_investment_plan": recommendation}

    return trader_node
