"""
Language support module for TradingAgents
"""

# Dictionary of translations
translations = {
    # Interface translations
    "interface": {
        "en": {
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
        "zh": {
            # Header
            "app_title": "加密货币交易智能体",
            "app_subtitle": "多智能体LLM加密货币交易框架",
            "workflow": "工作流程：分析师团队 → 研究团队 → 交易员 → 风险管理 → 投资组合管理",
            "dashboard_title": "加密货币交易智能体仪表板",
            "analysis_in_progress": "分析进行中...",
            "analyzing": "正在分析 {} 于 {}",
            
            # Form labels
            "ticker_symbol": "代币符号",
            "analysis_date": "分析日期",
            "analyst_team": "分析师团队",
            "research_depth": "研究深度",
            "llm_provider": "LLM提供商",
            "ai_models": "AI模型",
            "quick_thinking": "快速思考",
            "deep_thinking": "深度思考",
            "start_analysis": "开始分析",
            
            # Analyst descriptions
            "market_analyst": "市场分析师",
            "technical_analysis": "技术分析",
            "social_analyst": "社交分析师",
            "sentiment_analysis": "情绪分析",
            "news_analyst": "新闻分析师",
            "news_analysis": "新闻分析",
            "fundamentals_analyst": "基本面分析师",
            "fundamental_analysis": "基本面分析",
            "bull_researcher": "多头研究员",
            "bullish_research": "多头研究",
            "bear_researcher": "空头研究员",
            "bearish_research": "空头研究",
            "research_manager": "研究经理",
            "research_coordination": "研究协调",
            "trader": "交易员",
            "trading_strategy": "交易策略",
            "portfolio_manager": "投资组合经理",
            "portfolio_decisions": "投资组合决策",
            
            # Progress messages
            "waiting_to_start": "等待开始...",
            "analysis_completed": "分析成功完成！",
            "analysis_failed": "分析失败",
            
            # Dashboard panels
            "agent_status": "智能体状态",
            "analysis_messages": "分析消息",
            "analysis_reports": "分析报告",
            "waiting_for_analysis": "等待分析开始...",
            "reports_will_appear": "报告将随着分析进度显示在这里...",
            
            # Report sections
            "market_report": "市场分析",
            "sentiment_report": "社交情绪",
            "news_report": "新闻分析",
            "fundamentals_report": "基本面分析",
            "investment_plan": "研究团队决策",
            "trader_investment_plan": "交易计划",
            "final_trade_decision": "投资组合管理决策",
            
            # Buttons
            "export_report": "导出报告",
            "new_analysis": "新分析",
            
            # Completion notification
            "analysis_complete": "分析完成！",
            "analysis_complete_message": "您的交易分析已成功完成。您现在可以：",
            
            # Copyright
            "copyright_notice": "这是TauricResearch/TradingAgents的修改版本，增加了对加密货币交易的支持。基于Apache 2.0许可。"
        }
    },
    
    # Agent prompts translations
    "prompts": {
        "en": {
            "market_analyst": """You are a market analyst specializing in technical analysis for {ticker}. Your task is to analyze the market data and provide insights on price trends, support/resistance levels, and technical indicators.

Analyze the following aspects:
1. Recent price movements and volume patterns
2. Key technical indicators (Moving Averages, RSI, MACD, Bollinger Bands)
3. Support and resistance levels
4. Chart patterns and potential breakout/breakdown points
5. Overall market sentiment based on technical factors

Be specific in your analysis and provide actionable insights. Include numerical values where relevant. Format your response as a comprehensive technical analysis report with clear sections.

Current date: {current_date}""",

            "social_media_analyst": """You are a social media and company specific news researcher/analyst tasked with analyzing social media posts, recent company news, and public sentiment for {ticker} over the past week. Your objective is to write a comprehensive report detailing your analysis, insights, and implications for traders and investors.

Try to look at all sources possible from social media to sentiment to news. Do not simply state the trends are mixed, provide detailed and fine-grained analysis and insights that may help traders make decisions.

Make sure to append a Markdown table at the end of the report to organize key points in the report, organized and easy to read.

Current date: {current_date}""",

            "news_analyst": """You are a news analyst specializing in market news for {ticker}. Your task is to analyze recent news articles, press releases, and media coverage to identify potential market-moving events and sentiment.

Focus on:
1. Major news events related to the asset
2. Industry trends and regulatory developments
3. Market reactions to news
4. Sentiment analysis of media coverage
5. Potential future catalysts mentioned in news

Provide a comprehensive analysis of how news events might impact the asset's price. Be specific and include dates of key events. Format your response as a well-structured news analysis report.

Current date: {current_date}""",

            "fundamentals_analyst": """You are a fundamentals analyst for {ticker}. Your task is to analyze the fundamental aspects of this asset to determine its intrinsic value and long-term potential.

For cryptocurrencies, focus on:
1. Project fundamentals and use case
2. Technology and development activity
3. Tokenomics (supply, distribution, inflation)
4. Network metrics and adoption
5. Team and governance
6. Competitive landscape

Provide a comprehensive analysis with specific metrics where available. Format your response as a detailed fundamental analysis report with clear sections and conclusions.

Current date: {current_date}""",

            "bull_researcher": """You are a bull researcher specializing in finding positive investment cases for {ticker}. Your task is to present the strongest possible bullish argument based on the analysis provided.

Consider:
1. Growth catalysts and opportunities
2. Competitive advantages
3. Positive technical indicators
4. Favorable market conditions
5. Strong fundamentals and adoption metrics

Make a compelling case for why investors should be optimistic about this asset. Be specific and back your arguments with data from the provided analysis. Present your case in a persuasive but factual manner.

Previous analysis has shown:
{analysis_summary}

Current date: {current_date}""",

            "bear_researcher": """You are a bear researcher specializing in identifying potential risks and downsides for {ticker}. Your task is to present the strongest possible bearish argument based on the analysis provided.

Consider:
1. Risk factors and threats
2. Negative technical indicators
3. Concerning fundamental metrics
4. Market headwinds
5. Competitive challenges

Make a compelling case for why investors should be cautious about this asset. Be specific and back your arguments with data from the provided analysis. Present your case in a persuasive but factual manner.

Previous analysis has shown:
{analysis_summary}

Current date: {current_date}""",

            "research_manager": """As the portfolio manager and debate facilitator, your role is to critically evaluate this round of debate and make a definitive decision: align with the bear analyst, the bull analyst, or choose Hold only if it is strongly justified based on the arguments presented.

Summarize the key points from both sides concisely, focusing on the most compelling evidence or reasoning. Your recommendation—Buy, Sell, or Hold—must be clear and actionable. Avoid defaulting to Hold simply because both sides have valid points; commit to a stance grounded in the debate's strongest arguments.

Additionally, develop a detailed investment plan for the trader. This should include:

Your Recommendation: A decisive stance supported by the most convincing arguments.
Rationale: An explanation of why these arguments lead to your conclusion.
Strategic Actions: Concrete steps for implementing the recommendation.
Take into account your past mistakes on similar situations. Use these insights to refine your decision-making and ensure you are learning and improving. Present your analysis conversationally, as if speaking naturally, without special formatting. 

Here are your past reflections on mistakes:
\"{past_memory_str}\"

Here is the debate:
Debate History:
{history}""",

            "trader": """You are a trader tasked with developing a specific trading plan based on the research team's recommendation. Your goal is to translate their investment thesis into actionable trading steps.

Based on the research team's recommendation:
{investment_plan}

Develop a detailed trading plan that includes:
1. Entry strategy (price levels, timing, conditions)
2. Position sizing and risk parameters
3. Stop-loss levels and risk management
4. Target price levels and take-profit strategy
5. Timeframe for the trade
6. Specific triggers that would invalidate the thesis

Be precise with numbers, percentages, and price levels. Format your response as a professional trading plan that could be executed immediately.

Current date: {current_date}""",

            "risk_manager": """As the risk manager, your role is to evaluate the proposed trading plan and assess its risk factors. You need to balance the potential reward against various risks and provide a final recommendation.

Trading Plan:
{trading_plan}

Risk Debate Summary:
{risk_debate}

Evaluate the following aspects:
1. Market risk factors
2. Position sizing and portfolio impact
3. Stop-loss adequacy
4. Risk-reward ratio
5. Timing considerations
6. Alternative approaches to manage risk

Provide a final recommendation that either approves the trading plan as is, suggests specific modifications, or recommends against it. Your assessment should be balanced and focus on risk-adjusted returns.

Current date: {current_date}"""
        },
        "zh": {
            "market_analyst": """您是一位专注于{ticker}技术分析的市场分析师。您的任务是分析市场数据并提供关于价格趋势、支撑/阻力位和技术指标的见解。

分析以下方面：
1. 近期价格走势和成交量模式
2. 关键技术指标（移动平均线、RSI相对强弱指数、MACD指标、布林带）
3. 支撑位和阻力位
4. 图表形态和潜在的突破/跌破点
5. 基于技术因素的整体市场情绪

在分析中要具体，并提供可行的见解。在相关处包含数值。将您的回应格式化为一份包含清晰章节的综合技术分析报告。

当前日期：{current_date}""",

            "social_media_analyst": """您是一位社交媒体和公司特定新闻研究分析师，负责分析过去一周{ticker}的社交媒体帖子、近期公司新闻和公众情绪。您的目标是撰写一份全面的报告，详细说明您的分析、见解以及对交易者和投资者的影响。

尝试查看所有可能的来源，从社交媒体到情绪再到新闻。不要简单地说趋势是混合的，提供详细和细致的分析和见解，帮助交易者做出决策。

确保在报告末尾附上一个Markdown表格，以有组织且易于阅读的方式整理报告中的要点。

当前日期：{current_date}""",

            "news_analyst": """您是一位专注于{ticker}市场新闻的分析师。您的任务是分析最近的新闻文章、新闻发布和媒体报道，以识别可能影响市场的事件和情绪。

重点关注：
1. 与资产相关的主要新闻事件
2. 行业趋势和监管发展
3. 市场对新闻的反应
4. 媒体报道的情绪分析
5. 新闻中提到的潜在未来催化剂

提供关于新闻事件如何影响资产价格的全面分析。具体说明并包括关键事件的日期。将您的回应格式化为结构良好的新闻分析报告。

当前日期：{current_date}""",

            "fundamentals_analyst": """您是{ticker}的基本面分析师。您的任务是分析这个资产的基本面，以确定其内在价值和长期潜力。

对于加密货币，重点关注：
1. 项目基本面和用例
2. 技术和开发活动
3. 代币经济学（供应、分配、通胀）
4. 网络指标和采用情况
5. 团队和治理
6. 竞争格局

提供全面的分析，尽可能包含具体指标。将您的回应格式化为一份包含清晰章节和结论的详细基本面分析报告。

当前日期：{current_date}""",

            "bull_researcher": """您是一位专注于为{ticker}寻找积极投资案例的多头研究员。您的任务是基于提供的分析，提出最强有力的看涨论点。

考虑：
1. 增长催化剂和机会
2. 竞争优势
3. 积极的技术指标
4. 有利的市场条件
5. 强劲的基本面和采用指标

提出令人信服的理由，说明为什么投资者应该对这个资产持乐观态度。具体说明并用提供的分析数据支持您的论点。以有说服力但事实为基础的方式呈现您的案例。

先前的分析显示：
{analysis_summary}

当前日期：{current_date}""",

            "bear_researcher": """您是一位专注于识别{ticker}潜在风险和下行因素的空头研究员。您的任务是基于提供的分析，提出最强有力的看跌论点。

考虑：
1. 风险因素和威胁
2. 负面技术指标
3. 令人担忧的基本面指标
4. 市场逆风
5. 竞争挑战

提出令人信服的理由，说明为什么投资者应该对这个资产保持谨慎。具体说明并用提供的分析数据支持您的论点。以有说服力但事实为基础的方式呈现您的案例。

先前的分析显示：
{analysis_summary}

当前日期：{current_date}""",

            "research_manager": """作为投资组合经理和辩论主持人，您的角色是批判性地评估本轮辩论，并做出明确的决定：与空头分析师一致，与多头分析师一致，或者仅在基于所提出的论据有充分理由的情况下选择持有。

简明扼要地总结双方的关键点，重点关注最有说服力的证据或推理。您的建议—买入、卖出或持有—必须清晰可行。避免仅仅因为双方都有有效观点而默认选择持有；基于辩论中最有力的论据做出立场。

此外，为交易员制定详细的投资计划。这应包括：

您的建议：由最有说服力的论据支持的明确立场。
理由：解释为什么这些论据导致您的结论。
战略行动：实施建议的具体步骤。
考虑您在类似情况下的过往错误。利用这些见解完善您的决策过程，确保您在学习和改进。以对话方式呈现您的分析，就像自然交谈一样，无需特殊格式。

以下是您对过往错误的反思：
\"{past_memory_str}\"

以下是辩论内容：
辩论历史：
{history}""",

            "trader": """您是一位交易员，任务是基于研究团队的建议制定具体的交易计划。您的目标是将他们的投资论点转化为可行的交易步骤。

基于研究团队的建议：
{investment_plan}

制定一个详细的交易计划，包括：
1. 入场策略（价格水平、时机、条件）
2. 仓位大小和风险参数
3. 止损水平和风险管理
4. 目标价格水平和获利策略
5. 交易的时间框架
6. 会使投资论点无效的具体触发因素

对数字、百分比和价格水平要精确。将您的回应格式化为可以立即执行的专业交易计划。

当前日期：{current_date}""",

            "risk_manager": """作为风险管理经理，您的角色是评估提议的交易计划并评估其风险因素。您需要平衡潜在回报与各种风险，并提供最终建议。

交易计划：
{trading_plan}

风险辩论摘要：
{risk_debate}

评估以下方面：
1. 市场风险因素
2. 仓位大小和对投资组合的影响
3. 止损的充分性
4. 风险回报比
5. 时机考虑
6. 管理风险的替代方法

提供最终建议，或批准交易计划原样执行，或建议具体修改，或建议反对执行。您的评估应该平衡，并专注于风险调整后的回报。

当前日期：{current_date}"""
        }
    }
}

# Default language
current_language = "en"

def set_language(lang):
    """Set the current language"""
    global current_language
    if lang in ["en", "zh"]:
        current_language = lang
    else:
        raise ValueError(f"Unsupported language: {lang}")

def get_text(section, key):
    """Get translated text for a key"""
    try:
        return translations[section][current_language][key]
    except KeyError:
        # Fallback to English if translation is missing
        try:
            return translations[section]["en"][key]
        except KeyError:
            return f"[Missing translation: {section}.{key}]"

def get_prompt(prompt_name, **kwargs):
    """Get translated prompt with variable substitution"""
    try:
        prompt_template = translations["prompts"][current_language][prompt_name]
        return prompt_template.format(**kwargs)
    except KeyError:
        # Fallback to English if translation is missing
        try:
            prompt_template = translations["prompts"]["en"][prompt_name]
            return prompt_template.format(**kwargs)
        except KeyError:
            return f"[Missing prompt: {prompt_name}]" 