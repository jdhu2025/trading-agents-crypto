#!/usr/bin/env python3
"""
测试新项目结构
此脚本尝试导入关键模块，验证重组后的项目结构是否正常工作
"""

import sys
import os

def print_success(message):
    """打印成功消息"""
    print(f"\033[92m✓ {message}\033[0m")

def print_error(message):
    """打印错误消息"""
    print(f"\033[91m✗ {message}\033[0m")

def test_imports():
    """测试关键模块导入"""
    print("\n=== 测试模块导入 ===")
    
    try:
        from web.app import app
        print_success("成功导入 web.app")
    except Exception as e:
        print_error(f"导入 web.app 失败: {str(e)}")
    
    try:
        from tradingagents.i18n import get_text, get_prompt
        print_success("成功导入 tradingagents.i18n")
    except Exception as e:
        print_error(f"导入 tradingagents.i18n 失败: {str(e)}")
    
    try:
        from tradingagents.config.default import DEFAULT_CONFIG
        print_success("成功导入 tradingagents.config.default")
    except Exception as e:
        print_error(f"导入 tradingagents.config.default 失败: {str(e)}")
    
    try:
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        print_success("成功导入 tradingagents.graph.trading_graph")
    except Exception as e:
        print_error(f"导入 tradingagents.graph.trading_graph 失败: {str(e)}")

def check_file_structure():
    """检查文件结构"""
    print("\n=== 检查文件结构 ===")
    
    expected_dirs = [
        "web",
        "web/api",
        "web/templates",
        "web/static",
        "tradingagents/i18n",
        "tradingagents/config",
        "tradingagents/dataflows/sources",
        "docs",
        "tests",
        "scripts"
    ]
    
    expected_files = [
        "web/app.py",
        "web/simple.py",
        "web/__init__.py",
        "tradingagents/i18n/__init__.py",
        "tradingagents/config/default.py",
        "run_web.py"
    ]
    
    for dir_path in expected_dirs:
        if os.path.isdir(dir_path):
            print_success(f"目录存在: {dir_path}")
        else:
            print_error(f"目录不存在: {dir_path}")
    
    for file_path in expected_files:
        if os.path.isfile(file_path):
            print_success(f"文件存在: {file_path}")
        else:
            print_error(f"文件不存在: {file_path}")

def suggest_next_steps():
    """建议下一步操作"""
    print("\n=== 建议的下一步操作 ===")
    print("""
1. 完成i18n模块的中文翻译文件
2. 将数据源实现分离到独立文件
3. 更新所有导入路径
4. 运行测试确保功能正常
5. 更新文档以反映新的文件结构
6. 删除旧的重复文件
    """)

if __name__ == "__main__":
    print("开始测试新项目结构...")
    check_file_structure()
    test_imports()
    suggest_next_steps() 