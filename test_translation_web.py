#!/usr/bin/env python3
"""
测试web应用中的翻译功能
"""

import os
import sys
from tradingagents.i18n import set_language, current_language, translate_output

def test_translation_web():
    """测试web应用中的翻译功能"""
    # 设置语言
    set_language("zh")
    print(f"当前语言: {current_language}")
    
    # 创建配置
    config = {
        "api_key": "sk-i6ZFq8bcv5YEBmwq778f0e7d3fB74c8997E0E321F4855408",
        "backend_url": "https://api.laozhang.ai/v1"
    }
    
    # 测试内容
    test_content = {
        "market_report": """
        Market Analysis Report for BTC (Bitcoin)
        
        Technical Analysis Summary:
        
        Bitcoin is currently in a bullish trend, with the price having broken above the key resistance level of $65,000. The 50-day moving average is trending above the 200-day moving average, forming a golden cross pattern which is typically a strong bullish signal.
        
        Key support levels: $62,000, $58,500, $55,000
        Key resistance levels: $68,000, $70,000, $73,500
        """,
        
        "sentiment_report": """
        Social Media Sentiment Analysis for BTC
        
        Overall sentiment is positive, with a 15% increase in bullish discussions across Reddit and Twitter compared to last week. Retail investors remain optimistic about Bitcoin's long-term prospects.
        """,
        
        "news_report": """
        News Analysis for BTC
        
        Recent regulatory developments have been favorable for the crypto market, with several institutional investors increasing their Bitcoin holdings. The overall news sentiment is moderately positive.
        """,
        
        "fundamentals_report": """
        Fundamentals Analysis for BTC
        
        Bitcoin's network fundamentals remain strong, with active addresses growing and hash rate at all-time highs, indicating improved network security. On-chain metrics suggest accumulation by long-term holders.
        """
    }
    
    # 测试翻译
    print("\n===== 测试翻译功能 =====")
    for section_name, content in test_content.items():
        print(f"\n--- 翻译 {section_name} ---")
        try:
            translated = translate_output(content, config=config)
            print(f"原文:\n{content[:100]}...\n")
            print(f"译文:\n{translated[:100]}...\n")
        except Exception as e:
            print(f"翻译失败: {str(e)}")
            import traceback
            print(traceback.format_exc())

if __name__ == "__main__":
    test_translation_web() 