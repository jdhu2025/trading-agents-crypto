import time
import json
import traceback
from tradingagents.i18n import get_prompt, current_language


def create_portfolio_manager(llm, memory):
    def portfolio_manager_node(state) -> dict:
        # 获取必要的状态信息
        trader_investment_plan = state.get("trader_investment_plan", "")
        risk_debate_state = state.get("risk_debate_state", {})
        risk_decision = risk_debate_state.get("judge_decision", "")
        
        # 如果风险决策为空，使用交易员的投资计划
        if not risk_decision:
            risk_decision = "没有风险分析结果，将直接使用交易员的投资计划。"
        
        # 获取ticker和日期信息
        ticker = state.get("company_of_interest", "")
        current_date = state.get("trade_date", "")
        
        # 构建提示
        prompt = f"""作为投资组合经理，您需要做出最终的交易决策。
        
交易员的投资计划:
{trader_investment_plan}

风险管理的决策:
{risk_decision}

请基于以上信息，结合市场状况，做出最终的投资决策。考虑投资组合的整体平衡、风险分散和长期收益。
提供具体的行动计划，包括：
1. 是否执行交易员的建议
2. 如果需要调整，具体如何调整
3. 仓位大小的建议
4. 风险控制措施
"""
        
        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 使用i18n获取翻译后的提示
            try:
                i18n_prompt = get_prompt("portfolio_manager", ticker=ticker, current_date=current_date)
                prompt = i18n_prompt
            except:
                # 如果没有翻译，添加中文指令
                prompt = "请用中文回答以下问题，输出中文内容。\n\n" + prompt
        
        # 添加调试日志
        print(f"[DEBUG] Portfolio Manager processing for {ticker} on {current_date}")
        
        # 最多尝试3次
        max_retries = 3
        retry_delay = 5  # 秒
        
        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Portfolio Manager attempt {attempt+1}/{max_retries}")
                response = llm.invoke(prompt)
                final_decision = response.content
                break
            except Exception as e:
                print(f"[ERROR] Portfolio Manager attempt {attempt+1} failed: {str(e)}")
                print(traceback.format_exc())
                
                if attempt < max_retries - 1:
                    print(f"[INFO] Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    print("[ERROR] All Portfolio Manager attempts failed")
                    final_decision = f"投资组合经理处理失败: {str(e)}"
        
        # 添加调试日志
        print(f"[DEBUG] Portfolio Manager decision generated successfully")
        
        # 更新记忆
        if memory:
            try:
                situation = f"Ticker: {ticker}, Date: {current_date}\nTrader Plan: {trader_investment_plan}\nRisk Decision: {risk_decision}"
                memory.add_situations([(situation, final_decision)])
            except Exception as e:
                print(f"[WARNING] Failed to update memory: {str(e)}")
        
        return {"final_trade_decision": final_decision}
    
    return portfolio_manager_node 