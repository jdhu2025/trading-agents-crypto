import time
import json
import traceback
from tradingagents.i18n import get_prompt, current_language, current_language


def create_research_manager(llm, memory):
    def research_manager_node(state) -> dict:
        try:
            print(f"[DEBUG] Research Manager 开始执行，状态键: {list(state.keys())}")
            
            history = state["investment_debate_state"].get("history", "")
            market_research_report = state["market_report"]
            sentiment_report = state["sentiment_report"]
            news_report = state["news_report"]
            fundamentals_report = state["fundamentals_report"]

            investment_debate_state = state["investment_debate_state"]
            
            print(f"[DEBUG] Research Manager 成功获取所有报告")

            curr_situation = f"{market_research_report}\n\n{sentiment_report}\n\n{news_report}\n\n{fundamentals_report}"
            
            try:
                past_memories = memory.get_memories(curr_situation, n_matches=2)
                past_memory_str = ""
                for i, rec in enumerate(past_memories, 1):
                    past_memory_str += rec["recommendation"] + "\n\n"
            except Exception as e:
                print(f"[ERROR] Research Manager 获取记忆失败: {str(e)}")
                past_memory_str = "无法获取历史记忆。"
            
            print(f"[DEBUG] Research Manager 准备生成决策")

            # 使用固定的提示词，避免使用get_prompt可能导致的问题
            if current_language == "zh":
                prompt = f"""
                您是一位专门研究加密货币投资的研究经理。您的任务是：

                1. 审查以下关于{state.get('company_of_interest', 'BTC')}的看多和看空论点
                2. 提供平衡的综合分析
                3. 评估每个论点的强度
                4. 识别双方最有说服力的观点
                5. 确定哪种观点得到更好的证据支持
                6. 以清晰的投资论点总结，同时承认机会和风险

                请直接输出您的投资决策分析，不要以问答形式回复。

                看多论点历史：
                {history}

                看空论点历史：
                {past_memory_str}

                市场分析：
                {market_research_report}

                社交情绪：
                {sentiment_report}

                新闻分析：
                {news_report}

                基本面分析：
                {fundamentals_report}
                """
            else:
                prompt = f"""
                You are a research manager specializing in cryptocurrency investments. Your task is to:

                1. Review the following bullish and bearish arguments for {state.get('company_of_interest', 'BTC')}
                2. Provide a balanced synthesis
                3. Evaluate the strength of each argument
                4. Identify the most compelling points from both sides
                5. Determine which perspective is better supported by the evidence
                6. Conclude with a clear investment thesis that acknowledges both opportunities and risks

                Output your investment decision analysis directly, do not respond in a question-answer format.

                Bullish arguments history:
                {history}

                Bearish arguments history:
                {past_memory_str}

                Market Analysis:
                {market_research_report}

                Social Sentiment:
                {sentiment_report}

                News Analysis:
                {news_report}

                Fundamentals Analysis:
                {fundamentals_report}
                """
            
            # 创建明确的消息结构，避免生成通用AI回复
            messages = [
                {
                    "role": "system", 
                    "content": "你是一位专业的加密货币研究经理，负责评估多头和空头研究员的分析，并提供最终的投资决策。请直接输出你的投资决策分析，不要回答问题或提供额外解释。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # 添加调试日志
            print(f"[DEBUG] Research Manager 使用以下系统提示: {messages[0]['content'][:50]}...")
            
            try:
                response = llm.invoke(messages)
                print(f"[DEBUG] Research Manager LLM调用成功")
            except Exception as e:
                print(f"[ERROR] Research Manager LLM调用失败: {str(e)}")
                print(traceback.format_exc())
                # 创建一个默认响应
                from types import SimpleNamespace
                response = SimpleNamespace()
                response.content = f"由于技术原因，无法生成研究团队决策。错误: {str(e)}"

            new_investment_debate_state = {
                "judge_decision": response.content,
                "history": investment_debate_state.get("history", ""),
                "bear_history": investment_debate_state.get("bear_history", ""),
                "bull_history": investment_debate_state.get("bull_history", ""),
                "current_response": response.content,
                "count": investment_debate_state["count"],
            }

            # 添加调试日志，确保状态正确
            print(f"[DEBUG] Research Manager 完成执行，返回状态包含以下键: {list(state.keys())}")
            print(f"[DEBUG] Research Manager 返回新的状态: investment_plan 和 investment_debate_state")
            print(f"[DEBUG] Research Manager 决策内容长度: {len(response.content)}")
            print(f"[DEBUG] Research Manager 决策内容前100个字符: {response.content[:100]}")

            return {
                "investment_debate_state": new_investment_debate_state,
                "investment_plan": response.content,
            }
        except Exception as e:
            print(f"[ERROR] Research Manager节点发生异常: {str(e)}")
            print(traceback.format_exc())
            
            # 创建一个默认的返回值，确保流程不会中断
            default_content = "由于技术原因，无法生成研究团队决策。请检查系统日志。"
            
            # 尝试从现有状态获取investment_debate_state
            try:
                investment_debate_state = state.get("investment_debate_state", {"count": 0})
                new_investment_debate_state = {
                    "judge_decision": default_content,
                    "history": investment_debate_state.get("history", ""),
                    "bear_history": investment_debate_state.get("bear_history", ""),
                    "bull_history": investment_debate_state.get("bull_history", ""),
                    "current_response": default_content,
                    "count": investment_debate_state.get("count", 0),
                }
            except:
                new_investment_debate_state = {
                    "judge_decision": default_content,
                    "history": "",
                    "bear_history": "",
                    "bull_history": "",
                    "current_response": default_content,
                    "count": 0,
                }
            
            return {
                "investment_debate_state": new_investment_debate_state,
                "investment_plan": default_content,
            }

    return research_manager_node
