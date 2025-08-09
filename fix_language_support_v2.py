#!/usr/bin/env python3
"""
全面修复语言支持问题 V2
此脚本检查并修复所有模块的语言支持问题，确保在中文环境下输出中文内容
"""

import os
import re
import sys
import glob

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
    
    try:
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
    except Exception as e:
        print_color(f"处理文件 {file_path} 时出错: {str(e)}", Colors.FAIL)
        return False

def fix_i18n_module():
    """修复i18n模块"""
    i18n_init_path = os.path.join("tradingagents", "i18n", "__init__.py")
    
    # 修复i18n模块的current_language导出
    fix_file(i18n_init_path,
             "from .en import translations as en_translations\nfrom .zh import translations as zh_translations",
             "from .en import translations as en_translations\nfrom .zh import translations as zh_translations\n\n# 导出current_language供其他模块使用\n__all__ = ['current_language', 'set_language', 'get_text', 'get_prompt']")
    
    # 确保current_language被正确设置
    fix_file(i18n_init_path,
             "def set_language(lang):",
             """def set_language(lang):
    \"\"\"Set the current language\"\"\"
    global current_language
    print(f"Setting language to: {lang}")  # 调试信息""")

def fix_web_app():
    """修复Web应用中的语言设置"""
    web_app_path = os.path.join("web", "app.py")
    
    # 确保语言设置正确传递
    fix_file(web_app_path,
             "def change_language():",
             """def change_language():
    \"\"\"API endpoint to change the current language\"\"\"
    data = request.json
    lang = data.get('lang', 'en')
    
    if lang in ['en', 'zh']:
        # 设置全局语言
        from tradingagents.i18n import set_language
        set_language(lang)
        
        # 设置会话语言
        session['language'] = lang
        response = jsonify({'status': 'success', 'language': lang})
        response.set_cookie('language', lang, max_age=60*60*24*30)  # 30天过期
        return response""")

def fix_all_agent_modules():
    """修复所有智能体模块"""
    base_dir = os.getcwd()
    
    # 1. 修复所有分析师模块
    analyst_files = glob.glob(os.path.join(base_dir, "tradingagents", "agents", "analysts", "*.py"))
    for file_path in analyst_files:
        # 确保导入current_language
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if "from tradingagents.i18n import get_prompt" in content and "current_language" not in content:
            new_content = content.replace(
                "from tradingagents.i18n import get_prompt",
                "from tradingagents.i18n import get_prompt, current_language"
            )
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print_color(f"已添加current_language导入: {file_path}", Colors.GREEN)
            
        # 添加语言检查代码
        if "def create_" in content and "current_language" in content:
            # 检查是否有工具调用后的报告生成逻辑
            if "if len(result.tool_calls) == 0:" in content and "else:" in content:
                if "if current_language == \"zh\":" not in content:
                    # 添加中文报告生成逻辑
                    pattern = "if len(result.tool_calls) == 0:\n            report = result.content\n        else:"
                    replacement = """if len(result.tool_calls) == 0:
            report = result.content
        else:
            # 如果有工具调用但没有生成报告，创建一个报告
            # 根据当前语言设置不同的消息内容
            if current_language == "zh":
                system_content = "您是一位专业分析师。基于收集到的信息，请用中文撰写一份全面分析报告。"
                user_content = f"分析对象: {ticker}\\n日期: {current_date}\\n\\n请生成详细的中文分析报告。"
            else:
                system_content = "You are a professional analyst. Based on the information gathered, please write a comprehensive analysis report."
                user_content = f"Subject: {ticker}\\nDate: {current_date}\\n\\nPlease generate a detailed analysis report."
                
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
            
            # 使用相同的LLM但不绑定工具"""
                    
                    new_content = content.replace(pattern, replacement)
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print_color(f"已添加中文报告生成逻辑: {file_path}", Colors.GREEN)
    
    # 2. 修复所有研究员模块
    researcher_files = glob.glob(os.path.join(base_dir, "tradingagents", "agents", "researchers", "*.py"))
    for file_path in researcher_files:
        # 确保导入current_language
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if "from tradingagents.i18n import get_prompt" in content and "current_language" not in content:
            new_content = content.replace(
                "from tradingagents.i18n import get_prompt",
                "from tradingagents.i18n import get_prompt, current_language"
            )
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print_color(f"已添加current_language导入: {file_path}", Colors.GREEN)
            
        # 添加语言检查代码
        if "response = llm.invoke(prompt)" in content and "current_language" in content:
            if "# 确保在中文环境下输出中文内容" not in content:
                pattern = "response = llm.invoke(prompt)"
                replacement = """# 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 强制设置提示为中文
            chinese_prompt = f"请用中文回答以下问题。分析对象: {ticker}, 日期: {current_date}\\n\\n" + prompt
            response = llm.invoke(chinese_prompt)
        else:
            response = llm.invoke(prompt)"""
                
                new_content = content.replace(pattern, replacement)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print_color(f"已添加中文输出强制逻辑: {file_path}", Colors.GREEN)
    
    # 3. 修复所有风险管理模块
    risk_files = glob.glob(os.path.join(base_dir, "tradingagents", "agents", "risk_mgmt", "*.py"))
    for file_path in risk_files:
        # 确保导入current_language
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        if "from tradingagents.i18n import get_prompt" in content and "current_language" not in content:
            new_content = content.replace(
                "from tradingagents.i18n import get_prompt",
                "from tradingagents.i18n import get_prompt, current_language"
            )
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print_color(f"已添加current_language导入: {file_path}", Colors.GREEN)
            
        # 添加语言检查代码
        if "response = llm.invoke(prompt)" in content and "current_language" in content:
            if "# 确保在中文环境下输出中文内容" not in content:
                pattern = "response = llm.invoke(prompt)"
                replacement = """# 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 强制设置提示为中文
            chinese_prompt = f"请用中文回答以下问题。分析对象: {ticker}, 日期: {current_date}\\n\\n" + prompt
            response = llm.invoke(chinese_prompt)
        else:
            response = llm.invoke(prompt)"""
                
                new_content = content.replace(pattern, replacement)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print_color(f"已添加中文输出强制逻辑: {file_path}", Colors.GREEN)
    
    # 4. 修复交易员模块
    trader_path = os.path.join(base_dir, "tradingagents", "agents", "trader", "trader.py")
    with open(trader_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    if "from tradingagents.i18n import get_prompt" in content and "current_language" not in content:
        new_content = content.replace(
            "from tradingagents.i18n import get_prompt",
            "from tradingagents.i18n import get_prompt, current_language"
        )
        with open(trader_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print_color(f"已添加current_language导入: {trader_path}", Colors.GREEN)
        
    # 添加语言检查代码
    if "result = llm.invoke(messages)" in content and "current_language" in content:
        if "# 确保在中文环境下输出中文内容" not in content:
            pattern = "result = llm.invoke(messages)"
            replacement = """# 确保在中文环境下输出中文内容
        if current_language == "zh":
            # 强制设置提示为中文
            messages.insert(0, {
                "role": "system",
                "content": "请用中文回答以下问题，生成中文交易计划。"
            })
            
        result = llm.invoke(messages)"""
            
            new_content = content.replace(pattern, replacement)
            with open(trader_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print_color(f"已添加中文输出强制逻辑: {trader_path}", Colors.GREEN)

def create_debug_script():
    """创建一个调试脚本来检查语言设置是否正确传递"""
    debug_script_path = "debug_language.py"
    debug_script_content = """#!/usr/bin/env python3
\"\"\"
调试语言设置
此脚本检查语言设置是否正确传递到各个模块
\"\"\"

from tradingagents.i18n import current_language, set_language, get_text, get_prompt

def main():
    print(f"当前语言: {current_language}")
    
    # 测试切换语言
    set_language("zh")
    print(f"切换后语言: {current_language}")
    
    # 测试获取文本
    try:
        text = get_prompt("market_analyst", ticker="BTC", current_date="2025-08-08")
        print(f"市场分析师提示: {text[:100]}...")
    except Exception as e:
        print(f"获取提示时出错: {str(e)}")
    
    # 切换回英文
    set_language("en")
    print(f"切换回英文后语言: {current_language}")
    
    # 测试获取文本
    try:
        text = get_prompt("market_analyst", ticker="BTC", current_date="2025-08-08")
        print(f"Market analyst prompt: {text[:100]}...")
    except Exception as e:
        print(f"Error getting prompt: {str(e)}")

if __name__ == "__main__":
    main()
"""
    
    with open(debug_script_path, 'w', encoding='utf-8') as f:
        f.write(debug_script_content)
    print_color(f"已创建调试脚本: {debug_script_path}", Colors.GREEN)

def fix_language_support():
    """全面修复语言支持问题"""
    # 获取当前工作目录
    base_dir = os.getcwd()
    print_color(f"当前工作目录: {base_dir}", Colors.HEADER)
    
    # 确认是否在正确的项目目录中
    if not os.path.exists(os.path.join(base_dir, "tradingagents")):
        print_color("错误: 请在TradingAgents-crypto项目根目录中运行此脚本", Colors.FAIL)
        sys.exit(1)
    
    print_color("\n=== 开始全面修复语言支持问题 ===", Colors.HEADER)
    
    # 1. 修复i18n模块
    print_color("\n修复i18n模块...", Colors.HEADER)
    fix_i18n_module()
    
    # 2. 修复Web应用
    print_color("\n修复Web应用...", Colors.HEADER)
    fix_web_app()
    
    # 3. 修复所有智能体模块
    print_color("\n修复所有智能体模块...", Colors.HEADER)
    fix_all_agent_modules()
    
    # 4. 创建调试脚本
    print_color("\n创建调试脚本...", Colors.HEADER)
    create_debug_script()
    
    print_color("\n=== 语言支持问题修复完成 ===", Colors.HEADER)
    print_color("请运行 python debug_language.py 检查语言设置是否正确", Colors.WARNING)
    print_color("然后重启Web应用以应用更改", Colors.WARNING)

if __name__ == "__main__":
    try:
        fix_language_support()
    except Exception as e:
        print_color(f"错误: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()
        sys.exit(1) 