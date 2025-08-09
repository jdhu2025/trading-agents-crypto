from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json
import traceback
from tradingagents.i18n import get_prompt, current_language

def create_social_media_analyst(llm, toolkit):
    def social_media_analyst_node(state):
        try:
            current_date = state["trade_date"]
            ticker = state["company_of_interest"]
            company_name = state["company_of_interest"]

            if toolkit.config["online_tools"]:
                # 添加KOL观点分析工具
                if ticker.upper() in ["BTC", "ETH", "ADA", "SOL", "DOT", "XRP", "DOGE", "SHIB"]:
                    tools = [
                        toolkit.get_stock_news_openai,
                        toolkit.get_crypto_kol_insights  # 添加KOL观点分析工具
                    ]
                else:
                    tools = [toolkit.get_stock_news_openai]
            else:
                # 添加KOL观点分析工具
                if ticker.upper() in ["BTC", "ETH", "ADA", "SOL", "DOT", "XRP", "DOGE", "SHIB"]:
                    tools = [
                        toolkit.get_reddit_stock_info,
                        toolkit.get_crypto_kol_insights  # 添加KOL观点分析工具
                    ]
                else:
                    tools = [
                        toolkit.get_reddit_stock_info,
                    ]

            # 使用i18n模块获取提示
            system_message = get_prompt("social_media_analyst", ticker=ticker, current_date=current_date)

            prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "You are a helpful AI assistant, collaborating with other assistants."
                        " Use the provided tools to progress towards answering the question."
                        " If you are unable to fully answer, that's OK; another assistant with different tools"
                        " will help where you left off. Execute what you can to make progress."
                        " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                        " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                        " You have access to the following tools: {tool_names}.\n{system_message}"
                        "For your reference, the current date is {current_date}. The current company we want to analyze is {ticker}",
                    ),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )

            prompt = prompt.partial(system_message=system_message)
            prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
            prompt = prompt.partial(current_date=current_date)
            prompt = prompt.partial(ticker=ticker)

            chain = prompt | llm.bind_tools(tools)

            # 最多尝试3次
            max_retries = 3
            retry_delay = 5  # 秒
            
            for attempt in range(max_retries):
                try:
                    print(f"[DEBUG] Social Media Analyst attempt {attempt+1}/{max_retries}")
                    result = chain.invoke(state["messages"])
                    break  # 成功则跳出循环
                except Exception as e:
                    print(f"[ERROR] Social Media Analyst attempt {attempt+1} failed: {str(e)}")
                    print(traceback.format_exc())
                    
                    if attempt < max_retries - 1:
                        print(f"[INFO] Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # 指数退避
                    else:
                        print("[ERROR] All Social Media Analyst attempts failed")
                        # 创建一个简单的错误结果
                        return {
                            "messages": [],
                            "sentiment_report": f"无法完成社交媒体分析。请检查API连接。错误: {str(e)}"
                        }

            # 初始化报告
            report = ""

            # 如果没有工具调用，直接使用结果内容作为报告
            if len(result.tool_calls) == 0:
                report = result.content
            else:
                # 如果有工具调用，我们需要确保仍然生成报告
                # 创建消息列表而不是使用ChatPromptTemplate
                # 根据当前语言设置不同的消息内容
                if current_language == "zh":
                    system_content = "您是一位社交媒体分析师。基于收集到的信息，请撰写一份关于公司社交媒体情绪和公众认知的全面报告。包括具体趋势、关键讨论和整体情绪。特别关注X平台(Twitter)上的KOL观点和影响力分析。将您的回应格式化为一份结构良好的报告，包含清晰的章节和末尾的摘要表格。"
                    user_content = f"公司/加密货币: {ticker}\n日期: {current_date}\n\n请分析社交媒体情绪并生成报告，特别关注X平台上的KOL观点。"
                else:
                    system_content = "You are a social media analyst. Based on the information gathered, please write a comprehensive report about the social media sentiment and public perception of the company or cryptocurrency. Include specific trends, key discussions, and overall sentiment. Pay special attention to KOL opinions and influence analysis on X platform (Twitter). Format your response as a well-structured report with clear sections and a summary table at the end."
                    user_content = f"Company/Cryptocurrency: {ticker}\nDate: {current_date}\n\nPlease analyze social media sentiment and generate a report, with special focus on KOL opinions on X platform."
                    
                messages = [
                    {
                        "role": "system", 
                        "content": system_content
                    },
                    {
                        "role": "user", 
                        "content": user_content
                    }
                ]
                
                # 添加中文系统消息
                if current_language == "zh":
                    # 确保系统消息包含中文指令
                    messages[0]["content"] = "请用中文回答以下问题，输出中文内容。\n" + messages[0]["content"]
                
                # 使用相同的LLM但不绑定工具
                # 添加重试逻辑
                for attempt in range(max_retries):
                    try:
                        print(f"[DEBUG] Social Media Report generation attempt {attempt+1}/{max_retries}")
                        final_result = llm.invoke(messages)
                        report = final_result.content
                        break
                    except Exception as e:
                        print(f"[ERROR] Social Media Report generation attempt {attempt+1} failed: {str(e)}")
                        print(traceback.format_exc())
                        
                        if attempt < max_retries - 1:
                            print(f"[INFO] Retrying in {retry_delay} seconds...")
                            time.sleep(retry_delay)
                            retry_delay *= 2
                        else:
                            print("[ERROR] All Social Media Report generation attempts failed")
                            report = f"无法生成社交媒体分析报告。请检查API连接。错误: {str(e)}"

            return {
                "messages": [result] if 'result' in locals() else [],
                "sentiment_report": report,
            }
            
        except Exception as e:
            print(f"[ERROR] Social Media Analyst node failed: {str(e)}")
            print(traceback.format_exc())
            return {
                "messages": [],
                "sentiment_report": f"社交媒体分析过程中发生错误: {str(e)}"
            }

    return social_media_analyst_node
