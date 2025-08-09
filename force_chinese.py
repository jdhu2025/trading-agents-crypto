#!/usr/bin/env python3
"""
强制设置中文语言
此脚本会修改所有相关文件，强制设置中文为默认语言
"""

import os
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

def force_chinese():
    """强制设置中文语言"""
    # 获取当前工作目录
    base_dir = os.getcwd()
    print_color(f"当前工作目录: {base_dir}", Colors.HEADER)
    
    # 确认是否在正确的项目目录中
    if not os.path.exists(os.path.join(base_dir, "tradingagents")):
        print_color("错误: 请在TradingAgents-crypto项目根目录中运行此脚本", Colors.FAIL)
        sys.exit(1)
    
    print_color("\n=== 开始强制设置中文语言 ===", Colors.HEADER)
    
    # 1. 修改i18n模块的默认语言
    i18n_init_path = os.path.join(base_dir, "tradingagents", "i18n", "__init__.py")
    if os.path.exists(i18n_init_path):
        with open(i18n_init_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修改默认语言
        new_content = content.replace('current_language = "en"', 'current_language = "zh"')
        
        with open(i18n_init_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print_color("已设置默认语言为中文", Colors.GREEN)
    else:
        print_color(f"文件不存在: {i18n_init_path}", Colors.WARNING)
    
    # 2. 修改web应用的默认语言
    web_app_path = os.path.join(base_dir, "web", "app.py")
    if os.path.exists(web_app_path):
        with open(web_app_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修改默认语言
        if "current_language = 'en'" in content:
            new_content = content.replace("current_language = 'en'", "current_language = 'zh'")
            with open(web_app_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print_color("已设置Web应用默认语言为中文", Colors.GREEN)
        else:
            print_color("未找到Web应用中的语言设置", Colors.WARNING)
    else:
        print_color(f"文件不存在: {web_app_path}", Colors.WARNING)
    
    # 3. 修改所有分析师模块，强制使用中文输出
    for root, dirs, files in os.walk(os.path.join(base_dir, "tradingagents", "agents")):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 添加强制中文输出的代码
                if "def create_" in content and "llm.invoke" in content:
                    # 确保导入current_language
                    if "from tradingagents.i18n import" in content and "current_language" not in content:
                        new_content = content.replace(
                            "from tradingagents.i18n import",
                            "from tradingagents.i18n import current_language,"
                        )
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
                        print_color(f"已添加current_language导入: {file_path}", Colors.GREEN)
                    
                    # 添加强制中文提示
                    if "llm.invoke" in content and "# 强制使用中文输出" not in content:
                        # 读取更新后的内容
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # 替换所有llm.invoke调用
                        if "llm.invoke(prompt)" in content:
                            new_content = content.replace(
                                "llm.invoke(prompt)",
                                """# 强制使用中文输出
        chinese_prompt = "请用中文回答以下问题:\\n\\n" + prompt
        llm.invoke(chinese_prompt)"""
                            )
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(new_content)
                            print_color(f"已添加强制中文输出: {file_path}", Colors.GREEN)
                        
                        # 处理消息列表形式的调用
                        elif "llm.invoke(messages)" in content:
                            new_content = content.replace(
                                "llm.invoke(messages)",
                                """# 强制使用中文输出
        messages.insert(0, {
            "role": "system",
            "content": "请用中文回答以下问题，生成中文内容。"
        })
        llm.invoke(messages)"""
                            )
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(new_content)
                            print_color(f"已添加强制中文输出: {file_path}", Colors.GREEN)
    
    print_color("\n=== 强制设置中文语言完成 ===", Colors.HEADER)
    print_color("请重启Web应用以应用更改", Colors.WARNING)

if __name__ == "__main__":
    try:
        force_chinese()
    except Exception as e:
        print_color(f"错误: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()
        sys.exit(1) 