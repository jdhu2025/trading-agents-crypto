#!/usr/bin/env python3
"""
测试翻译功能
"""

import os
import sys
from tradingagents.i18n import set_language, current_language, translate_output
from tradingagents.config.default import DEFAULT_CONFIG

def test_translation():
    """测试翻译功能"""
    # 创建配置
    config = DEFAULT_CONFIG.copy()
    
    # 手动设置API密钥和API URL
    # 这里仅用于测试，实际应用中应从环境变量或安全存储中获取
    config["api_key"] = "sk-i6ZFq8bcv5YEBmwq778f0e7d3fB74c8997E0E321F4855408"  # 替换为您的API密钥
    config["backend_url"] = "https://api.laozhang.ai/v1"  # 设置中转API URL
    
    print(f"使用API密钥: {config['api_key'][:5]}...{config['api_key'][-4:]}")
    print(f"使用API URL: {config['backend_url']}")
    
    # 测试文本
    test_text = """
    Market Analysis Report for BTC (Bitcoin)
    
    Technical Analysis Summary:
    
    Bitcoin is currently in a bullish trend, with the price having broken above the key resistance level of $65,000. The 50-day moving average is trending above the 200-day moving average, forming a golden cross pattern which is typically a strong bullish signal. RSI (Relative Strength Index) is at 68, indicating strong momentum but not yet in overbought territory.
    
    Key support levels: $62,000, $58,500, $55,000
    Key resistance levels: $68,000, $70,000, $73,500
    
    Volume analysis shows increasing buying pressure, with above-average volume on up days compared to down days.
    
    On-chain metrics:
    - Active addresses have increased by 12% over the past month
    - Exchange outflows exceed inflows, suggesting accumulation
    - Mining hash rate is at an all-time high, indicating strong network security
    
    The current market structure suggests a continuation of the uptrend, with potential for testing the all-time high around $69,000 in the near term.
    """
    
    # 设置语言为中文
    print(f"当前语言: {current_language}")
    set_language("zh")
    print(f"设置语言为中文后: {current_language}")
    
    # 翻译文本
    print("\n开始翻译...")
    translated = translate_output(test_text, config=config)
    
    # 输出结果
    print("\n原文:")
    print(test_text)
    print("\n译文:")
    print(translated)

if __name__ == "__main__":
    test_translation() 