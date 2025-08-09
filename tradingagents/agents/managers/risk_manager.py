import time
import json
import traceback
from tradingagents.i18n import get_prompt, current_language


def create_risk_manager(llm, memory):
    def risk_manager_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        
        trader_decision = state["trader_investment_plan"]
        
        # 获取ticker和日期信息
        ticker = state.get("company_of_interest", "")
        current_date = state.get("trade_date", "")
        
        # 添加调试日志
        print(f"[DEBUG] Risk Manager processing for {ticker} on {current_date}")
        print(f"[DEBUG] Trader decision received: {trader_decision[:100]}...")
        
        curr_situation = f"Trader Decision: {trader_decision}"
        
        # 安全地获取记忆
        past_memories = []
        if memory:
            try:
                past_memories = memory.get_memories(curr_situation, n_matches=2)
            except Exception as e:
                print(f"[WARNING] Failed to get memories: {str(e)}")

        past_memory_str = ""
        for i, rec in enumerate(past_memories, 1):
            past_memory_str += rec["recommendation"] + "\n\n"

        # 尝试使用i18n获取翻译后的提示
        try:
            prompt = get_prompt("risk_manager", ticker=ticker, current_date=current_date)
        except:
            # 如果没有翻译，使用默认英文提示
            prompt = f"""As a Risk Manager, your role is to evaluate the trader's investment plan and the risk debate that followed. You need to make a final decision on how to proceed with the investment, considering all perspectives and balancing risk and reward.

Trader's Investment Plan:
{trader_decision}

Risk Debate History:
{history}

Based on this information, please provide your final risk assessment and decision. Consider both the potential upside and downside risks, and make a clear recommendation on whether to:
1. Proceed with the trader's plan as is
2. Modify the plan to reduce risk (specify how)
3. Modify the plan to increase potential reward (specify how)
4. Reject the plan entirely and suggest an alternative approach

Your decision should be well-reasoned and consider the overall risk profile of the portfolio."""
        
        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 在提示词前添加中文输出指令
            prompt = "请用中文回答以下问题，输出中文内容。\n\n" + prompt
        
        # 最多尝试3次
        max_retries = 3
        retry_delay = 5  # 秒
        
        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Risk Manager attempt {attempt+1}/{max_retries}")
                response = llm.invoke(prompt)
                decision = response.content
                break
            except Exception as e:
                print(f"[ERROR] Risk Manager attempt {attempt+1} failed: {str(e)}")
                print(traceback.format_exc())
                
                if attempt < max_retries - 1:
                    print(f"[INFO] Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    print("[ERROR] All Risk Manager attempts failed")
                    decision = f"风险管理器处理失败: {str(e)}"
        
        # 添加调试日志
        print(f"[DEBUG] Risk Manager decision generated successfully")
        
        # 更新记忆
        if memory:
            try:
                memory.add_situations([(curr_situation, decision)])
            except Exception as e:
                print(f"[WARNING] Failed to update memory: {str(e)}")
        
        # 更新风险辩论状态
        new_risk_debate_state = risk_debate_state.copy()
        new_risk_debate_state["judge_decision"] = decision
        
        return {
            "risk_debate_state": new_risk_debate_state,
            "risk_manager_decision": decision  # 添加这个键以便投资组合经理使用
        }
    
    return risk_manager_node 