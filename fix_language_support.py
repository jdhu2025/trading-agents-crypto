#!/usr/bin/env python3
"""
修复语言支持问题
此脚本检查并修复所有分析师、研究员和交易员模块的语言支持问题
"""

import os
import re
import sys

# 定义颜色输出
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_color(text, color):
    """带颜色打印文本"""
    print(f"{color}{text}{Colors.ENDC}")

def fix_file(file_path, pattern, replacement):
    """修复文件中的语言支持问题"""
    if not os.path.exists(file_path):
        print_color(f"文件不存在: {file_path}", Colors.WARNING)
        return False
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否需要修改
    if pattern in content:
        # 应用修改
        new_content = content.replace(pattern, replacement)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print_color(f"已修复: {file_path}", Colors.GREEN)
        return True
    else:
        print_color(f"无需修改: {file_path}", Colors.BLUE)
        return False

def fix_language_support():
    """修复所有模块的语言支持问题"""
    # 获取当前工作目录
    base_dir = os.getcwd()
    print_color(f"当前工作目录: {base_dir}", Colors.HEADER)
    
    # 确认是否在正确的项目目录中
    if not os.path.exists(os.path.join(base_dir, "tradingagents")):
        print_color("错误: 请在TradingAgents-crypto项目根目录中运行此脚本", Colors.FAIL)
        sys.exit(1)
    
    print_color("\n=== 开始修复语言支持问题 ===", Colors.HEADER)
    
    # 1. 修复市场分析师模块
    market_analyst_path = os.path.join(base_dir, "tradingagents/agents/analysts/market_analyst.py")
    fix_file(market_analyst_path, 
             "            # 使用相同的LLM但不绑定工具\n            final_result = llm.invoke(messages)\n            report = final_result.content", 
             """            # 如果有工具调用但没有生成报告，创建一个报告
            # 根据当前语言设置不同的消息内容
            if current_language == "zh":
                system_content = "您是一位市场分析师。基于收集到的信息，请撰写一份关于公司技术分析的全面报告。包括价格趋势、技术指标、支撑/阻力位和整体市场情绪。将您的回应格式化为一份结构良好的技术分析报告。"
                user_content = f"公司: {ticker}\\n日期: {current_date}\\n\\n请进行技术分析并生成报告。"
            else:
                system_content = "You are a market analyst. Based on the information gathered, please write a comprehensive technical analysis report for the company. Include price trends, technical indicators, support/resistance levels, and overall market sentiment. Format your response as a well-structured technical analysis report."
                user_content = f"Company: {ticker}\\nDate: {current_date}\\n\\nPlease perform technical analysis and generate a report."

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

            # 使用相同的LLM但不绑定工具
            final_result = llm.invoke(messages)
            report = final_result.content""")
    
    # 2. 修复基本面分析师模块
    fundamentals_analyst_path = os.path.join(base_dir, "tradingagents/agents/analysts/fundamentals_analyst.py")
    fix_file(fundamentals_analyst_path, 
             "            # 使用相同的LLM但不绑定工具\n            final_result = llm.invoke(messages)\n            report = final_result.content", 
             """            # 如果有工具调用但没有生成报告，创建一个报告
            # 根据当前语言设置不同的消息内容
            if current_language == "zh":
                system_content = "您是一位基本面分析师。基于收集到的信息，请撰写一份关于公司基本面的全面分析报告。对于加密货币，重点关注项目基本面、技术和开发活动、代币经济学、网络指标、团队和治理以及竞争格局。将您的回应格式化为一份结构良好的基本面分析报告。"
                user_content = f"公司/代币: {ticker}\\n日期: {current_date}\\n\\n请进行基本面分析并生成报告。"
            else:
                system_content = "You are a fundamentals analyst. Based on the information gathered, please write a comprehensive fundamental analysis report for the company or cryptocurrency. For cryptocurrencies, focus on project fundamentals, technology and development activity, tokenomics, network metrics, team and governance, and competitive landscape. Format your response as a well-structured fundamental analysis report."
                user_content = f"Company/Token: {ticker}\\nDate: {current_date}\\n\\nPlease perform fundamental analysis and generate a report."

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

            # 使用相同的LLM但不绑定工具
            final_result = llm.invoke(messages)
            report = final_result.content""")
    
    # 3. 修复社交媒体分析师模块
    social_analyst_path = os.path.join(base_dir, "tradingagents/agents/analysts/social_media_analyst.py")
    fix_file(social_analyst_path, 
             "                # 创建消息列表而不是使用ChatPromptTemplate", 
             """                # 根据当前语言设置不同的消息内容
                if current_language == "zh":
                    system_content = "您是一位社交媒体分析师。基于收集到的信息，请撰写一份关于公司社交媒体情绪和公众认知的全面报告。包括具体趋势、关键讨论和整体情绪。将您的回应格式化为一份结构良好的报告，包含清晰的章节和末尾的摘要表格。"
                    user_content = f"公司: {ticker}\\n日期: {current_date}\\n\\n请分析社交媒体情绪并生成报告。"
                else:
                    system_content = "You are a social media analyst. Based on the information gathered, please write a comprehensive report about the social media sentiment and public perception of the company. Include specific trends, key discussions, and overall sentiment. Format your response as a well-structured report with clear sections and a summary table at the end."
                    user_content = f"Company: {ticker}\\nDate: {current_date}\\n\\nPlease analyze the social media sentiment and generate a report."
                
                # 创建消息列表而不是使用ChatPromptTemplate""")
    
    # 4. 修复研究经理模块
    research_manager_path = os.path.join(base_dir, "tradingagents/agents/managers/research_manager.py")
    fix_file(research_manager_path, 
             "        result = llm.invoke(messages)", 
             """        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            messages[0]["content"] = get_prompt("research_manager", ticker=ticker, current_date=current_date)
        
        result = llm.invoke(messages)""")
    
    # 5. 修复风险管理模块
    risk_manager_path = os.path.join(base_dir, "tradingagents/agents/risk_mgmt/neutral_debator.py")
    fix_file(risk_manager_path, 
             "        response = llm.invoke(prompt)", 
             """        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            prompt = get_prompt("neutral_risk_analyst", ticker=ticker, current_date=current_date)
        
        response = llm.invoke(prompt)""")
    
    risk_manager_path = os.path.join(base_dir, "tradingagents/agents/risk_mgmt/aggresive_debator.py")
    fix_file(risk_manager_path, 
             "        response = llm.invoke(prompt)", 
             """        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            prompt = get_prompt("aggressive_risk_analyst", ticker=ticker, current_date=current_date)
        
        response = llm.invoke(prompt)""")
    
    risk_manager_path = os.path.join(base_dir, "tradingagents/agents/risk_mgmt/conservative_debator.py")
    fix_file(risk_manager_path, 
             "        response = llm.invoke(prompt)", 
             """        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            prompt = get_prompt("conservative_risk_analyst", ticker=ticker, current_date=current_date)
        
        response = llm.invoke(prompt)""")
    
    risk_manager_path = os.path.join(base_dir, "tradingagents/agents/risk_mgmt/risk_manager.py")
    fix_file(risk_manager_path, 
             "        response = llm.invoke(prompt)", 
             """        # 确保在中文环境下输出中文内容
        if current_language == "zh":
            prompt = get_prompt("risk_manager", ticker=ticker, current_date=current_date)
        
        response = llm.invoke(prompt)""")
    
    print_color("\n=== 语言支持问题修复完成 ===", Colors.HEADER)
    print_color("注意: 请重启Web应用以应用更改", Colors.WARNING)

if __name__ == "__main__":
    try:
        fix_language_support()
    except Exception as e:
        print_color(f"错误: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()
        sys.exit(1) 