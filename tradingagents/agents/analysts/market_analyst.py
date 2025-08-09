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


def market_analyst_node(llm, memory=None):
    """市场分析师节点"""
    from langchain.prompts import ChatPromptTemplate
    from langchain.chains import LLMChain
    
    # 创建市场分析师提示模板
    prompt = ChatPromptTemplate.from_messages([
        ("system", get_prompt("market_analyst_system")),
        ("human", get_prompt("market_analyst_task", ticker="{ticker}", current_date="{current_date}", market_data="{market_data}")),
    ])
    
    # 创建市场分析师链
    chain = LLMChain(llm=llm, prompt=prompt)
    
    def market_analyst_node_inner(state):
        """市场分析师节点函数"""
        print(f"[DEBUG] Market Analyst processing state: {state.keys()}")
        
        # 获取ticker和date，兼容不同的键名
        if "ticker" in state:
            ticker = state["ticker"]
        elif "company_of_interest" in state:
            ticker = state["company_of_interest"]
        else:
            print("[ERROR] No ticker or company_of_interest found in state")
            return {"market_report": "无法获取股票代码信息"}
        
        if "current_date" in state:
            current_date = state["current_date"]
        elif "trade_date" in state:
            current_date = state["trade_date"]
        else:
            print("[ERROR] No current_date or trade_date found in state")
            return {"market_report": "无法获取日期信息"}
        
        # 获取市场数据
        try:
            from tradingagents.dataflows.yfin_utils import get_market_data
            market_data = get_market_data(ticker, current_date)
            print(f"[DEBUG] Got market data for {ticker} on {current_date}")
        except Exception as e:
            print(f"[ERROR] Failed to get market data: {str(e)}")
            market_data = "Error fetching market data. Using placeholder data for analysis."
        
        # 构建消息
        messages = {
            "ticker": ticker,
            "current_date": current_date,
            "market_data": market_data
        }
        
        # 添加到状态
        state["messages"] = messages
        
        # 最多尝试3次
        max_retries = 3
        retry_delay = 5  # 秒
        
        for attempt in range(max_retries):
            try:
                print(f"[DEBUG] Market Analyst attempt {attempt+1}/{max_retries}")
                result = chain.invoke(state["messages"])
                market_report = result["text"]
                
                # 添加到内存
                if memory:
                    try:
                        memory.add_situations(ticker, current_date, "market_analysis", market_report)
                    except Exception as mem_error:
                        print(f"[WARNING] Failed to add to memory: {str(mem_error)}")
                
                # 更新状态
                return {"market_report": market_report}
            except Exception as e:
                print(f"[ERROR] Market Analyst attempt {attempt+1} failed: {str(e)}")
                print(traceback.format_exc())
                
                if attempt < max_retries - 1:
                    print(f"[INFO] Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                else:
                    print("[ERROR] All Market Analyst attempts failed")
                    # 返回一个简单的报告，以便流程可以继续
                    return {"market_report": f"无法完成市场分析。请检查API连接。错误: {str(e)}"}
    
    return market_analyst_node_inner


def create_market_analyst(llm, toolkit):
    # 为了向后兼容，保留此函数但直接返回market_analyst_node
    return market_analyst_node(llm) 