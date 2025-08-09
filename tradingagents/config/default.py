import os

# 从原始default_config.py复制的默认配置

# 默认配置
DEFAULT_CONFIG = {
    # 基本路径配置
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")),
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
    "data_dir": os.getenv("TRADINGAGENTS_DATA_DIR", "./data"),
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")),
        "tradingagents/dataflows/cache",
    ),
    
    # LLM配置
    "llm": {
        "openai_api_key": os.getenv("OPENAI_API_KEY", ""),  # 从环境变量获取
        "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY", ""),  # 从环境变量获取
        "google_api_key": os.getenv("GOOGLE_API_KEY", ""),  # 从环境变量获取
        "provider": "openai",  # 可选: openai, anthropic, google
        "model": "gpt-3.5-turbo",  # 默认模型
        "temperature": 0.7,
        "deep_thinking_temperature": 0.2,
        "quick_thinking_temperature": 0.5,
    },
    
    # LLM设置
    "llm_provider": "openai",
    "deep_think_llm": "o4-mini",
    "quick_think_llm": "gpt-4o-mini",
    "api_key": os.getenv("OPENAI_API_KEY", ""),  # 从环境变量获取API密钥
    "backend_url": "https://api.openai.com/v1",  # 使用标准OpenAI API URL
    
    # 数据源配置
    "data_sources": {
        "finnhub_api_key": os.getenv("FINNHUB_API_KEY", ""),  # 从环境变量获取
        "reddit_client_id": os.getenv("REDDIT_CLIENT_ID", ""),  # 从环境变量获取
        "reddit_client_secret": os.getenv("REDDIT_CLIENT_SECRET", ""),  # 从环境变量获取
        "reddit_user_agent": "TradingAgents/0.1",
    },
    
    # X平台(Twitter)API配置
    "twitter_api": {
        "api_key": "121db38a226a4e12b413f527f07f15d8",  # TwitterAPI.io API密钥
        "base_url": "https://api.twitterapi.io/v1",     # TwitterAPI.io基础URL
        "search_endpoint": "/tweet/search",             # 推文搜索端点
        "user_endpoint": "/user/info",                  # 用户信息端点
        "user_tweets_endpoint": "/user/tweets",         # 用户推文端点
    },
    
    # 加密货币KOL配置
    "crypto_kols": {
        "VitalikButerin": "以太坊创始人",
        "cz_binance": "币安CEO",
        "saylor": "MicroStrategy CEO，比特币支持者",
        "elonmusk": "特斯拉CEO，对加密货币有重大影响",
        "CathieDWood": "ARK Invest CEO，加密货币投资者",
        "APompliano": "加密货币投资者和播客主持人",
        "RaoulGMI": "Real Vision创始人，宏观投资者",
        "woonomic": "加密货币分析师",
        "100trillionUSD": "比特币分析师，股票到流量模型创建者",
        "nic__carter": "Castle Island Ventures合伙人",
        "realDonaldTrump": "美国总统，加密货币政策影响者",
        "coolish_paulwei": "paulwei@coolish，加密货币KOL",
        "larry_lawliet": "larrylawliet.eth，加密货币KOL",
        "SBF_FTX": "FTX创始人",
        "justinsuntron": "波场TRON创始人",
        "brian_armstrong": "Coinbase CEO",
        "hasufl": "加密货币研究员",
        "AriDavidPaul": "BlockTower Capital创始人",
        "CryptoHayes": "BitMEX联合创始人",
        "balajis": "加密货币投资者和企业家"
    },
    
    # 内存配置
    "memory": {
        "use_memory": True,
        "memory_path": "./data/memory",
    },
    
    # 语言配置
    "language": "en",  # 可选: en, zh
    
    # 日志配置
    "logging": {
        "level": "INFO",
        "file": "./logs/trading_agents.log",
    },
    
    # Web配置
    "web": {
        "host": "0.0.0.0",
        "port": 8080,
        "debug": False,
    },
    
    # 辩论和讨论设置
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    
    # 工具设置
    "online_tools": True,
}
