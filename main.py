from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.config.default import DEFAULT_CONFIG
from datetime import datetime

# Create a custom config
# config = DEFAULT_CONFIG.copy()
# config["llm_provider"] = "google"  # Use a different model
# config["backend_url"] = "https://generativelanguage.googleapis.com/v1"  # Use a different backend
# config["deep_think_llm"] = "gemini-2.0-flash"  # Use a different model
# config["quick_think_llm"] = "gemini-2.0-flash"  # Use a different model
# config["max_debate_rounds"] = 1  # Increase debate rounds
# config["online_tools"] = True  # Increase debate rounds

# Initialize with custom config
ta = TradingAgentsGraph(debug=True)

# 获取当前日期
current_date = datetime.now().strftime("%Y-%m-%d")

# forward propagate with cryptocurrency
decision = ta.propagate("BTC", current_date)
print(decision)

# Memorize mistakes and reflect
# ta.reflect_and_remember(1000) # parameter is the position returns
