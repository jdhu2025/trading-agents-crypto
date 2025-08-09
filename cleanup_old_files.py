#!/usr/bin/env python3
"""
清理脚本 - 删除已迁移的旧文件
此脚本将删除已经迁移到新结构的旧文件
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

def ask_confirmation(message):
    """请求用户确认"""
    response = input(f"{message} (y/n): ").lower().strip()
    return response == 'y' or response == 'yes'

def delete_file(file_path):
    """删除文件，如果存在"""
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            print_color(f"已删除: {file_path}", Colors.GREEN)
            return True
        except Exception as e:
            print_color(f"无法删除 {file_path}: {str(e)}", Colors.FAIL)
            return False
    else:
        print_color(f"文件不存在: {file_path}", Colors.WARNING)
        return False

def delete_directory(dir_path):
    """删除目录，如果为空"""
    if os.path.exists(dir_path) and os.path.isdir(dir_path):
        try:
            if len(os.listdir(dir_path)) == 0:
                os.rmdir(dir_path)
                print_color(f"已删除空目录: {dir_path}", Colors.GREEN)
                return True
            else:
                print_color(f"目录非空，跳过: {dir_path}", Colors.WARNING)
                return False
        except Exception as e:
            print_color(f"无法删除目录 {dir_path}: {str(e)}", Colors.FAIL)
            return False
    else:
        print_color(f"目录不存在: {dir_path}", Colors.WARNING)
        return False

def cleanup_old_files():
    """清理已迁移的旧文件"""
    # 获取当前工作目录
    base_dir = os.getcwd()
    print_color(f"当前工作目录: {base_dir}", Colors.HEADER)
    
    # 确认是否在正确的项目目录中
    if not os.path.exists(os.path.join(base_dir, "tradingagents")) or not os.path.exists(os.path.join(base_dir, "web")):
        print_color("错误: 请在TradingAgents-crypto项目根目录中运行此脚本", Colors.FAIL)
        sys.exit(1)
    
    # 确认用户意图
    if not ask_confirmation("此脚本将删除已迁移到新结构的旧文件。是否继续？"):
        print_color("操作已取消", Colors.WARNING)
        sys.exit(0)
    
    print_color("\n=== 开始清理旧文件 ===", Colors.HEADER)
    
    # 要删除的文件列表
    files_to_delete = [
        "web_app.py",              # 已移动到 web/app.py
        "simple_web.py",           # 已移动到 web/simple.py
        "web_app_vercel.py",       # 已移动到 web/vercel.py
        "BILINGUAL_IMPLEMENTATION_PLAN.md",  # 已移动到 docs/
        "CRYPTO_MODIFICATIONS.md",  # 已移动到 docs/
        "VERCEL_DEPLOYMENT.md",    # 已移动到 docs/
        "VERCEL_TEST.md",          # 已移动到 docs/
        "FUNCTIONALITY_DESCRIPTION.md",  # 已移动到 docs/
        "test_crypto.py",          # 已移动到 tests/
        "push_simple.ps1",         # 已移动到 scripts/
        "tradingagents/default_config.py",  # 已移动到 tradingagents/config/default.py
    ]
    
    # 删除文件
    deleted_count = 0
    for file_path in files_to_delete:
        full_path = os.path.join(base_dir, file_path)
        if delete_file(full_path):
            deleted_count += 1
    
    print_color(f"\n已删除 {deleted_count} 个文件", Colors.BLUE)
    
    # 最后处理i18n.py，因为它是特殊情况
    if os.path.exists(os.path.join(base_dir, "tradingagents/i18n.py")):
        if ask_confirmation("i18n.py已拆分到i18n目录中。是否删除原始文件？"):
            delete_file(os.path.join(base_dir, "tradingagents/i18n.py"))
    
    print_color("\n=== 清理完成 ===", Colors.HEADER)
    print_color("注意: 请确保所有功能正常工作后再删除旧文件", Colors.WARNING)

if __name__ == "__main__":
    try:
        cleanup_old_files()
    except Exception as e:
        print_color(f"错误: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()
        sys.exit(1) 