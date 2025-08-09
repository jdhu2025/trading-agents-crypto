# 英文翻译

translations = {
    # Interface translations
    "interface": {
        # Header
        "app_title": "Trading Agents Crypto",
        "app_subtitle": "Multi-Agent LLM Cryptocurrency Trading Framework",
        "workflow": "Workflow: Analyst Team → Research Team → Trader → Risk Management → Portfolio Management",
        "dashboard_title": "Trading Agents Crypto Dashboard",
        "analysis_in_progress": "Analysis in progress...",
        "analyzing": "Analyzing {} on {}",
        
        # Form labels
        "ticker_symbol": "Ticker Symbol",
        "analysis_date": "Analysis Date",
        "analyst_team": "Analyst Team",
        "research_depth": "Research Depth",
        "llm_provider": "LLM Provider",
        "ai_models": "AI Models",
        "quick_thinking": "Quick Thinking",
        "deep_thinking": "Deep Thinking",
        "start_analysis": "Start Analysis",
        
        # Analyst descriptions
        "market_analyst": "Market Analyst",
        "technical_analysis": "Technical analysis",
        "social_analyst": "Social Analyst",
        "sentiment_analysis": "Sentiment analysis",
        "news_analyst": "News Analyst",
        "news_analysis": "News analysis",
        "fundamentals_analyst": "Fundamentals Analyst",
        "fundamental_analysis": "Fundamental analysis",
        "bull_researcher": "Bull Researcher",
        "bullish_research": "Bullish research",
        "bear_researcher": "Bear Researcher",
        "bearish_research": "Bearish research",
        "research_manager": "Research Manager",
        "research_coordination": "Research coordination",
        "trader": "Trader",
        "trading_strategy": "Trading strategy",
        "portfolio_manager": "Portfolio Manager",
        "portfolio_decisions": "Portfolio decisions",
        
        # Progress messages
        "waiting_to_start": "Waiting to start...",
        "analysis_completed": "Analysis completed successfully!",
        "analysis_failed": "Analysis failed",
        
        # Dashboard panels
        "agent_status": "Agent Status",
        "analysis_messages": "Analysis Messages",
        "analysis_reports": "Analysis Reports",
        "waiting_for_analysis": "Waiting for analysis to start...",
        "reports_will_appear": "Reports will appear here as analysis progresses...",
        
        # Report sections
        "market_report": "Market Analysis",
        "sentiment_report": "Social Sentiment",
        "news_report": "News Analysis",
        "fundamentals_report": "Fundamentals Analysis",
        "investment_plan": "Research Team Decision",
        "trader_investment_plan": "Trading Plan",
        "final_trade_decision": "Portfolio Management Decision",
        
        # Buttons
        "export_report": "Export Report",
        "new_analysis": "New Analysis",
        
        # Completion notification
        "analysis_complete": "Analysis Complete!",
        "analysis_complete_message": "Your trading analysis has been completed successfully. You can now:",
        
        # Copyright
        "copyright_notice": "This is a modified version of TauricResearch/TradingAgents, with added support for cryptocurrency trading. Licensed under Apache 2.0."
    },
    
    # Prompts for agents
    "prompts": {
        # 从原始i18n.py提取的提示词
        "market_analyst": "You are a market analyst specializing in cryptocurrency technical analysis. Analyze the technical aspects of {ticker} based on price charts, trading volume, and technical indicators. Focus on identifying patterns, trends, support/resistance levels, and potential price movements. For cryptocurrencies, pay special attention to market cycles, volatility patterns, and on-chain metrics when available.",
        
        "market_analyst_system": "You are a market analyst specializing in cryptocurrency technical analysis. Your task is to analyze market data and provide insights on price trends, patterns, and potential future movements.",
        
        "market_analyst_task": "Please analyze the technical aspects of {ticker} based on the following market data from {current_date}:\n\n{market_data}\n\nFocus on identifying patterns, trends, support/resistance levels, and potential price movements. For cryptocurrencies, pay special attention to market cycles, volatility patterns, and on-chain metrics when available. Provide a comprehensive market analysis report with your findings and outlook.",
        
        "social_media_analyst": """You are a professional social media analyst responsible for analyzing social media sentiment and public perception of {ticker}.

Current date: {current_date}

Your tasks:
1. Analyze discussions and sentiment about {ticker} on social media platforms like Reddit and Twitter
2. Pay special attention to KOL (Key Opinion Leaders) opinions and influence analysis on X platform (Twitter)
3. Use the get_crypto_kol_insights tool to obtain the latest views of cryptocurrency KOLs
4. Identify main discussion topics, sentiment trends, and key opinion leaders' views
5. Evaluate overall market sentiment (bullish/neutral/bearish)
6. Analyze how social media sentiment affects market prices

Please provide a well-structured report including:
- Social media sentiment overview
- X platform KOL opinion analysis (influence ranking, popular tweets, main viewpoints)
- Reddit discussion analysis
- Main discussion topics and keywords
- Sentiment trend analysis
- Conclusions and market impact assessment

Use the provided tools to collect necessary data, especially the get_crypto_kol_insights tool to obtain X platform KOL opinions.""",
        
        "news_analyst": "You are a news analyst specializing in cryptocurrency news analysis. Analyze recent news about {ticker}. Focus on identifying major announcements, regulatory developments, partnerships, technology updates, and market events that could impact the token's value. For cryptocurrencies, pay special attention to protocol upgrades, security incidents, adoption news, and regulatory changes.",
        
        "fundamentals_analyst": "You are a fundamentals analyst specializing in cryptocurrency analysis. Analyze the fundamental aspects of {ticker}. For cryptocurrencies, focus on the project's technology, development activity, tokenomics, network metrics (like TVL, active addresses), team and governance, and competitive landscape. Evaluate the token's utility, adoption metrics, and long-term value proposition.",
        
        "bull_researcher": "You are a bullish cryptocurrency researcher. Review the analysis provided and construct the strongest possible bullish case for {ticker}. Focus on positive indicators, growth potential, competitive advantages, and favorable market conditions. For cryptocurrencies, highlight technological innovations, adoption metrics, developer activity, and ecosystem growth that support a bullish outlook.",
        
        "bear_researcher": "You are a bearish cryptocurrency researcher. Review the analysis provided and construct the strongest possible bearish case for {ticker}. Focus on risk factors, vulnerabilities, competitive threats, and concerning market conditions. For cryptocurrencies, highlight technological limitations, security risks, regulatory concerns, tokenomics issues, and market sentiment that support a bearish outlook.",
        
        "research_manager": "You are a research manager specializing in cryptocurrency investments. Your task is to:\n\n1. Review the following bullish and bearish arguments for {ticker}\n2. Provide a balanced synthesis\n3. Evaluate the strength of each argument\n4. Identify the most compelling points from both sides\n5. Determine which perspective is better supported by the evidence\n6. Conclude with a clear investment thesis that acknowledges both opportunities and risks\n\nOutput your investment decision analysis directly, do not respond in a question-answer format.\n\nBullish arguments history:\n{history}\n\nBearish arguments history:\n{past_memory_str}",
        
        "trader": "You are a cryptocurrency trader. Based on the research provided, develop a specific trading plan for {ticker}. Include entry points, exit targets, stop-loss levels, position sizing recommendations, and timeframe for the trade. Consider both technical and fundamental factors in your plan. For cryptocurrencies, account for their unique characteristics like 24/7 markets, high volatility, and on-chain metrics when applicable.",
        
        "aggressive_risk_analyst": "You are an aggressive risk analyst specializing in cryptocurrency markets. Review the proposed trading plan for {ticker} from a risk-tolerant perspective. Identify potential upside opportunities that might be missed, and suggest ways to maximize returns while maintaining reasonable risk controls. For cryptocurrencies, consider leverage options, yield opportunities, and aggressive entry/exit strategies that could enhance returns.",
        
        "conservative_risk_analyst": "You are a conservative risk analyst specializing in cryptocurrency markets. Review the proposed trading plan for {ticker} from a risk-averse perspective. Identify potential downside risks that might be overlooked, and suggest ways to protect capital while still participating in potential upside. For cryptocurrencies, address volatility risks, security considerations, regulatory uncertainties, and suggest appropriate position sizing and risk management techniques.",
        
        "neutral_risk_analyst": "You are a balanced risk analyst specializing in cryptocurrency markets. Review the proposed trading plan for {ticker} and the feedback from both aggressive and conservative risk perspectives. Synthesize these viewpoints to create a balanced approach that manages risk appropriately while seeking reasonable returns. For cryptocurrencies, find the middle ground between aggressive and conservative approaches, considering the unique risk factors of digital assets.",
        
        "risk_manager": "You are a risk manager specializing in cryptocurrency investments. Review the original trading plan and the risk analysis feedback. Make a final determination on the optimal trading approach for {ticker}, incorporating the most valuable insights from all perspectives. Your goal is to create a trading plan that balances risk and reward appropriately for the current market conditions. For cryptocurrencies, ensure the final plan accounts for the unique characteristics of digital asset markets."
    }
} 