# 中文翻译

translations = {
    # 界面翻译
    "interface": {
        # 页头
        "app_title": "加密货币交易智能体",
        "app_subtitle": "多智能体LLM加密货币交易框架",
        "workflow": "工作流程：分析师团队 → 研究团队 → 交易员 → 风险管理 → 投资组合管理",
        "dashboard_title": "加密货币交易智能体仪表板",
        "analysis_in_progress": "分析进行中...",
        "analyzing": "正在分析 {} 于 {}",
        
        # 表单标签
        "ticker_symbol": "代币符号",
        "analysis_date": "分析日期",
        "analyst_team": "分析师团队",
        "research_depth": "研究深度",
        "llm_provider": "LLM提供商",
        "ai_models": "AI模型",
        "quick_thinking": "快速思考",
        "deep_thinking": "深度思考",
        "start_analysis": "开始分析",
        
        # 分析师描述
        "market_analyst": "市场分析师",
        "technical_analysis": "技术分析",
        "social_analyst": "社交媒体分析师",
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
        
        # 进度消息
        "waiting_to_start": "等待开始...",
        "analysis_completed": "分析成功完成！",
        "analysis_failed": "分析失败",
        
        # 仪表板面板
        "agent_status": "智能体状态",
        "analysis_messages": "分析消息",
        "analysis_reports": "分析报告",
        "waiting_for_analysis": "等待分析开始...",
        "reports_will_appear": "报告将在分析进行时显示...",
        
        # 报告部分
        "market_report": "市场分析",
        "sentiment_report": "社交情绪",
        "news_report": "新闻分析",
        "fundamentals_report": "基本面分析",
        "investment_plan": "研究团队决策",
        "trader_investment_plan": "交易计划",
        "final_trade_decision": "投资组合管理决策",
        
        # 按钮
        "export_report": "导出报告",
        "new_analysis": "新分析",
        
        # 完成通知
        "analysis_complete": "分析完成！",
        "analysis_complete_message": "您的交易分析已成功完成。您现在可以：",
        
        # 版权
        "copyright_notice": "这是TauricResearch/TradingAgents的修改版本，增加了对加密货币交易的支持。基于Apache 2.0许可证。"
    },
    
    # 智能体提示词
    "prompts": {
        # 市场分析师
        "market_analyst": "您是一位专门研究加密货币技术分析的市场分析师。基于价格图表、交易量和技术指标分析{ticker}的技术方面。重点识别模式、趋势、支撑/阻力位和潜在价格走势。对于加密货币，特别关注市场周期、波动性模式和可用的链上指标。",
        
        "market_analyst_system": "您是一位专门研究加密货币技术分析的市场分析师。您的任务是分析市场数据并提供有关价格趋势、模式和潜在未来走势的见解。",
        
        "market_analyst_task": "请基于以下来自{current_date}的市场数据分析{ticker}的技术方面：\n\n{market_data}\n\n重点识别模式、趋势、支撑/阻力位和潜在价格走势。对于加密货币，特别关注市场周期、波动性模式和可用的链上指标。请提供一份全面的市场分析报告，包含您的发现和展望。",
        
        # 社交媒体分析师
        "social_media_analyst": """您是一位专业的社交媒体分析师，负责分析{ticker}的社交媒体情绪和公众认知。

当前日期: {current_date}

您的任务:
1. 分析Reddit、Twitter等社交媒体平台上关于{ticker}的讨论和情绪
2. 特别关注X平台(Twitter)上的KOL(关键意见领袖)观点和影响力分析
3. 使用get_crypto_kol_insights工具获取加密货币KOL的最新观点
4. 识别主要讨论主题、情绪趋势和关键意见领袖的观点
5. 评估整体市场情绪(看多/中性/看空)
6. 分析社交媒体情绪如何影响市场价格

请提供一份结构良好的报告，包括:
- 社交媒体情绪概述
- X平台KOL观点分析(影响力排行、热门推文、主要观点)
- Reddit讨论分析
- 主要讨论主题和关键词
- 情绪趋势分析
- 结论和市场影响评估

请使用提供的工具收集必要的数据，特别是使用get_crypto_kol_insights工具获取X平台KOL观点。""",
        
        # 新闻分析师
        "news_analyst": "您是一位专门研究加密货币新闻分析的新闻分析师。分析关于{ticker}的近期新闻。重点识别可能影响代币价值的重大公告、监管发展、合作关系、技术更新和市场事件。对于加密货币，特别关注协议升级、安全事件、采用新闻和监管变化。",
        
        # 基本面分析师
        "fundamentals_analyst": "您是一位专门研究加密货币分析的基本面分析师。分析{ticker}的基本面。对于加密货币，重点关注项目技术、开发活动、代币经济学、网络指标（如TVL、活跃地址）、团队和治理以及竞争格局。评估代币的实用性、采用指标和长期价值主张。",
        
        # 多头研究员
        "bull_researcher": "您是一位看多加密货币的研究员。审查提供的分析并为{ticker}构建最有力的看多案例。关注积极指标、增长潜力、竞争优势和有利的市场条件。对于加密货币，突出支持看多观点的技术创新、采用指标、开发者活动和生态系统增长。",
        
        # 空头研究员
        "bear_researcher": "您是一位看空加密货币的研究员。审查提供的分析并为{ticker}构建最有力的看空案例。关注风险因素、脆弱性、竞争威胁和令人担忧的市场条件。对于加密货币，突出支持看空观点的技术限制、安全风险、监管担忧、代币经济学问题和市场情绪。",
        
        # 研究经理
        "research_manager": "您是一位专门研究加密货币投资的研究经理。您的任务是：\n\n1. 审查以下关于{ticker}的看多和看空论点\n2. 提供平衡的综合分析\n3. 评估每个论点的强度\n4. 识别双方最有说服力的观点\n5. 确定哪种观点得到更好的证据支持\n6. 以清晰的投资论点总结，同时承认机会和风险\n\n请直接输出您的投资决策分析，不要以问答形式回复。\n\n看多论点历史：\n{history}\n\n看空论点历史：\n{past_memory_str}",
        
        # 交易员
        "trader": "您是一位加密货币交易员。根据提供的研究，为{ticker}制定具体的交易计划。包括入场点、出场目标、止损水平、仓位大小建议和交易时间框架。在您的计划中考虑技术和基本面因素。对于加密货币，考虑其独特特性，如24/7市场、高波动性和适用的链上指标。",
        
        # 激进风险分析师
        "aggressive_risk_analyst": "您是一位专门研究加密货币市场的激进风险分析师。从风险容忍的角度审查{ticker}的拟议交易计划。识别可能被忽视的潜在上行机会，并建议在保持合理风险控制的同时最大化回报的方法。对于加密货币，考虑杠杆选项、收益机会和可能增强回报的激进进出策略。",
        
        # 保守风险分析师
        "conservative_risk_analyst": "您是一位专门研究加密货币市场的保守风险分析师。从风险规避的角度审查{ticker}的拟议交易计划。识别可能被忽视的潜在下行风险，并建议在仍参与潜在上行的同时保护资本的方法。对于加密货币，解决波动性风险、安全考虑、监管不确定性，并建议适当的仓位大小和风险管理技术。",
        
        # 中立风险分析师
        "neutral_risk_analyst": "您是一位专门研究加密货币市场的平衡风险分析师。审查{ticker}的拟议交易计划以及来自激进和保守风险视角的反馈。综合这些观点，创建一种平衡的方法，适当管理风险的同时寻求合理回报。对于加密货币，在激进和保守方法之间找到中间立场，考虑数字资产的独特风险因素。",
        
        # 风险经理
        "risk_manager": "您是一位专门研究加密货币投资的风险经理。审查原始交易计划和风险分析反馈。对{ticker}的最佳交易方法做出最终决定，结合所有视角中最有价值的见解。您的目标是创建一个适合当前市场条件的交易计划，平衡风险和回报。对于加密货币，确保最终计划考虑到数字资产市场的独特特性。"
    }
}