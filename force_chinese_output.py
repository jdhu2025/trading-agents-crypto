#!/usr/bin/env python3
"""
强制中文输出脚本
保留英文提示词但强制所有模块在中文环境下输出中文
"""

import os
import re
import glob

# 要修改的文件模式
ANALYST_FILES = os.path.join("tradingagents", "agents", "analysts", "*.py")
RESEARCHER_FILES = os.path.join("tradingagents", "agents", "researchers", "*.py")
RISK_FILES = os.path.join("tradingagents", "agents", "risk_mgmt", "*.py")
TRADER_FILES = os.path.join("tradingagents", "agents", "trader", "*.py")
MANAGER_FILES = os.path.join("tradingagents", "agents", "managers", "*.py")

def add_chinese_system_message(file_path):
    """添加中文系统消息到LLM调用前"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 确保导入current_language
        if "from tradingagents.i18n import current_language" not in content:
            if "from tradingagents.i18n import get_prompt" in content:
                content = content.replace(
                    "from tradingagents.i18n import get_prompt",
                    "from tradingagents.i18n import get_prompt, current_language"
                )
            else:
                # 添加导入语句到文件顶部
                import_section_end = content.find("\n\n", content.find("import"))
                if import_section_end > 0:
                    content = content[:import_section_end] + "\nfrom tradingagents.i18n import current_language" + content[import_section_end:]
        
        # 添加中文系统消息到LLM调用前
        modified = False
        
        # 处理使用messages列表的情况
        if "messages = [" in content and "llm.invoke(messages)" in content:
            if "# 添加中文系统消息" not in content:
                content = content.replace(
                    "result = llm.invoke(messages)",
                    """# 添加中文系统消息
        if current_language == "zh":
            chinese_system_msg = {"role": "system", "content": "请用中文回答以下问题，输出中文内容。"}
            # 检查是否已有系统消息
            has_system = False
            for msg in messages:
                if msg.get("role") == "system":
                    has_system = True
                    # 修改现有系统消息
                    msg["content"] = "请用中文回答以下问题，输出中文内容。\\n" + msg["content"]
                    break
            
            # 如果没有系统消息，添加一个
            if not has_system:
                messages.insert(0, chinese_system_msg)
        
        result = llm.invoke(messages)"""
                )
                modified = True
        
        # 处理使用prompt字符串的情况
        if "response = llm.invoke(prompt)" in content:
            if "# 添加中文系统消息" not in content:
                content = content.replace(
                    "response = llm.invoke(prompt)",
                    """# 添加中文系统消息
        if current_language == "zh":
            # 在提示词前添加中文输出指令
            prompt = "请用中文回答以下问题，输出中文内容。\\n\\n" + prompt
        
        response = llm.invoke(prompt)"""
                )
                modified = True
        
        # 处理研究员输出前缀
        if "Bull Analyst:" in content:
            content = content.replace(
                'argument = f"Bull Analyst: {response.content}"',
                'argument = f"多头研究员: {response.content}" if current_language == "zh" else f"Bull Analyst: {response.content}"'
            )
            modified = True
        
        if "Bear Analyst:" in content:
            content = content.replace(
                'argument = f"Bear Analyst: {response.content}"',
                'argument = f"空头研究员: {response.content}" if current_language == "zh" else f"Bear Analyst: {response.content}"'
            )
            modified = True
        
        # 处理风险分析师输出前缀
        if "Risky Analyst:" in content:
            content = content.replace(
                'argument = f"Risky Analyst: {response.content}"',
                'argument = f"激进风险分析师: {response.content}" if current_language == "zh" else f"Risky Analyst: {response.content}"'
            )
            modified = True
        
        if "Conservative Analyst:" in content:
            content = content.replace(
                'argument = f"Conservative Analyst: {response.content}"',
                'argument = f"保守风险分析师: {response.content}" if current_language == "zh" else f"Conservative Analyst: {response.content}"'
            )
            modified = True
        
        if "Neutral Analyst:" in content:
            content = content.replace(
                'argument = f"Neutral Analyst: {response.content}"',
                'argument = f"中立风险分析师: {response.content}" if current_language == "zh" else f"Neutral Analyst: {response.content}"'
            )
            modified = True
        
        if modified:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
        return False
    
    except Exception as e:
        print(f"处理文件 {file_path} 时出错: {str(e)}")
        return False

def process_files(pattern):
    """处理匹配模式的所有文件"""
    files = glob.glob(pattern)
    modified_count = 0
    
    for file_path in files:
        if add_chinese_system_message(file_path):
            print(f"已修改: {file_path}")
            modified_count += 1
        else:
            print(f"无需修改: {file_path}")
    
    return modified_count

def main():
    """主函数"""
    print("开始强制中文输出修复...")
    
    total_modified = 0
    
    print("\n处理分析师文件...")
    total_modified += process_files(ANALYST_FILES)
    
    print("\n处理研究员文件...")
    total_modified += process_files(RESEARCHER_FILES)
    
    print("\n处理风险管理文件...")
    total_modified += process_files(RISK_FILES)
    
    print("\n处理交易员文件...")
    total_modified += process_files(TRADER_FILES)
    
    print("\n处理管理员文件...")
    total_modified += process_files(MANAGER_FILES)
    
    print(f"\n修复完成！共修改了 {total_modified} 个文件。")
    print("请重启Web应用以应用更改。")

if __name__ == "__main__":
    main() 