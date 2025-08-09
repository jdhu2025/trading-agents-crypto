from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json
import traceback
from tradingagents.i18n import get_prompt, current_language


def _is_crypto_symbol(symbol: str) -> bool:
    """
    Detect if a symbol is likely a cryptocurrency
    Uses a whitelist approach for known crypto symbols and excludes known stock patterns
    """
    # Known crypto symbols (most common ones)
    crypto_symbols = {
        'BTC', 'ETH', 'ADA', 'SOL', 'DOT', 'AVAX', 'MATIC', 'LINK', 'UNI', 'AAVE',
        'XRP', 'LTC', 'BCH', 'EOS', 'TRX', 'XLM', 'VET', 'ALGO', 'ATOM', 'LUNA',
        'NEAR', 'FTM', 'CRO', 'SAND', 'MANA', 'AXS', 'GALA', 'ENJ', 'CHZ', 'BAT',
        'ZEC', 'DASH', 'XMR', 'DOGE', 'SHIB', 'PEPE', 'FLOKI', 'BNB', 'USDT', 'USDC',
        'TON', 'ICP', 'HBAR', 'THETA', 'FIL', 'ETC', 'MKR', 'APT', 'LDO', 'OP',
        'IMX', 'GRT', 'RUNE', 'FLOW', 'EGLD', 'XTZ', 'MINA', 'ROSE', 'KAVA'
    }
    
    # Known stock symbols (to avoid false positives)
    stock_symbols = {
        'AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX', 'DIS', 'AMD',
        'INTC', 'CRM', 'ORCL', 'ADBE', 'CSCO', 'PEP', 'KO', 'WMT', 'JNJ', 'PFE',
        'V', 'MA', 'HD', 'UNH', 'BAC', 'XOM', 'CVX', 'LLY', 'ABBV', 'COST',
        'AVGO', 'TMO', 'ACN', 'DHR', 'TXN', 'LOW', 'QCOM', 'HON', 'UPS', 'MDT'
    }
    
    symbol_upper = symbol.upper()
    
    # If it's a known stock symbol, it's definitely not crypto
    if symbol_upper in stock_symbols:
        return False
    
    # If it's a known crypto symbol, it's definitely crypto
    if symbol_upper in crypto_symbols:
        return True
    
    # For unknown symbols, be conservative and assume it's a stock
    # unless it has typical crypto characteristics
    if len(symbol) >= 5:  # Most stocks are 4+ characters
        return False
    
    # Short symbols (2-4 chars) could be crypto if they don't look like stocks
    if len(symbol) <= 4 and symbol.isalnum() and not any(c in symbol for c in ['.', '-', '_']):
        # Additional heuristic: crypto symbols often have certain patterns
        return True
    
    return False


def create_fundamentals_analyst(llm, toolkit):
    def fundamentals_analyst_node(state):
        try:
            print(f"[DEBUG] Fundamentals Analyst processing state: {state.keys()}")
            
            # 获取ticker和date，兼容不同的键名
            if "ticker" in state:
                ticker = state["ticker"]
            elif "company_of_interest" in state:
                ticker = state["company_of_interest"]
            else:
                print("[ERROR] No ticker or company_of_interest found in state")
                return {"fundamentals_report": "无法获取股票代码信息"}
            
            if "current_date" in state:
                current_date = state["current_date"]
            elif "trade_date" in state:
                current_date = state["trade_date"]
            else:
                print("[ERROR] No current_date or trade_date found in state")
                return {"fundamentals_report": "无法获取日期信息"}

            # Check if we're dealing with crypto or stocks
            is_crypto = _is_crypto_symbol(ticker)
            
            if is_crypto:
                # Use crypto-specific tools
                tools = [toolkit.get_crypto_fundamentals_analysis, toolkit.get_crypto_market_analysis]
            else:
                # Use stock-specific tools (original functionality)
                if toolkit.config["online_tools"]:
                    tools = [toolkit.get_fundamentals_openai]
                else:
                    tools = [
                        toolkit.get_finnhub_company_insider_sentiment,
                        toolkit.get_finnhub_company_insider_transactions,
                        toolkit.get_simfin_balance_sheet,
                        toolkit.get_simfin_cashflow,
                        toolkit.get_simfin_income_stmt,
                    ]

            # 使用i18n模块获取提示
            system_message = get_prompt("fundamentals_analyst", ticker=ticker, current_date=current_date)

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
                        "For your reference, the current date is {current_date}. The company we want to look at is {ticker}",
                    ),
                    MessagesPlaceholder(variable_name="messages"),
                ]
            )

            prompt = prompt.partial(system_message=system_message)
            prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
            prompt = prompt.partial(current_date=current_date)
            prompt = prompt.partial(ticker=ticker)

            # 最多尝试3次
            max_retries = 3
            retry_delay = 5  # 秒
            
            result = None
            for attempt in range(max_retries):
                try:
                    print(f"[DEBUG] Fundamentals Analyst attempt {attempt+1}/{max_retries}")
                    chain = prompt | llm.bind_tools(tools)
                    result = chain.invoke(state["messages"])
                    break
                except Exception as e:
                    print(f"[ERROR] Fundamentals Analyst attempt {attempt+1} failed: {str(e)}")
                    print(traceback.format_exc())
                    
                    if attempt < max_retries - 1:
                        print(f"[INFO] Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # 指数退避
                    else:
                        print("[ERROR] All Fundamentals Analyst attempts failed")
                        return {"fundamentals_report": f"无法完成基本面分析。请检查API连接。错误: {str(e)}"}

            report = ""

            if result and len(result.tool_calls) == 0:
                report = result.content
            else:
                # 如果有工具调用但没有生成报告，创建一个报告
                # 根据当前语言设置不同的消息内容
                if current_language == "zh":
                    system_content = "您是一位基本面分析师。基于收集到的信息，请撰写一份关于公司基本面的全面分析报告。对于加密货币，重点关注项目基本面、技术和开发活动、代币经济学、网络指标、团队和治理以及竞争格局。将您的回应格式化为一份结构良好的基本面分析报告。"
                    user_content = f"公司/代币: {ticker}\n日期: {current_date}\n\n请进行基本面分析并生成报告。"
                else:
                    system_content = "You are a fundamentals analyst. Based on the information gathered, please write a comprehensive fundamental analysis report for the company or cryptocurrency. For cryptocurrencies, focus on project fundamentals, technology and development activity, tokenomics, network metrics, team and governance, and competitive landscape. Format your response as a well-structured fundamental analysis report."
                    user_content = f"Company/Token: {ticker}\nDate: {current_date}\n\nPlease perform fundamental analysis and generate a report."
                    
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
                for attempt in range(max_retries):
                    try:
                        print(f"[DEBUG] Fundamentals Report generation attempt {attempt+1}/{max_retries}")
                        final_result = llm.invoke(messages)
                        report = final_result.content
                        break
                    except Exception as e:
                        print(f"[ERROR] Fundamentals Report generation attempt {attempt+1} failed: {str(e)}")
                        print(traceback.format_exc())
                        
                        if attempt < max_retries - 1:
                            print(f"[INFO] Retrying in {retry_delay} seconds...")
                            time.sleep(retry_delay)
                            retry_delay *= 2
                        else:
                            print("[ERROR] All Fundamentals Report generation attempts failed")
                            report = f"无法生成基本面分析报告。请检查API连接。错误: {str(e)}"

            return {
                "messages": [result] if result else [],
                "fundamentals_report": report,
            }
        except Exception as e:
            print(f"[ERROR] Fundamentals Analyst node failed: {str(e)}")
            print(traceback.format_exc())
            return {"fundamentals_report": f"基本面分析过程中发生错误: {str(e)}"}

    return fundamentals_analyst_node 