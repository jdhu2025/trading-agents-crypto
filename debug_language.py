#!/usr/bin/env python3
"""
调试语言设置
此脚本检查语言设置是否正确传递到各个模块
"""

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
