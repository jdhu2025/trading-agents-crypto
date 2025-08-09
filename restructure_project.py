#!/usr/bin/env python3
"""
TradingAgents-Crypto 项目结构重组脚本
此脚本将当前项目结构重组为更清晰的结构，同时保持功能不变
"""

import os
import shutil
import re
from pathlib import Path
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

def create_directory(path):
    """创建目录，如果不存在"""
    if not os.path.exists(path):
        os.makedirs(path)
        print_color(f"创建目录: {path}", Colors.GREEN)

def copy_file(src, dst):
    """复制文件，确保目标目录存在"""
    dst_dir = os.path.dirname(dst)
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)
    
    if os.path.exists(src):
        shutil.copy2(src, dst)
        print_color(f"复制文件: {src} -> {dst}", Colors.BLUE)
    else:
        print_color(f"源文件不存在: {src}", Colors.WARNING)

def update_imports(file_path, old_path_pattern, new_path_pattern):
    """更新Python文件中的导入语句"""
    if not os.path.exists(file_path) or not file_path.endswith('.py'):
        return
    
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # 更新导入语句
    updated_content = re.sub(old_path_pattern, new_path_pattern, content)
    
    if content != updated_content:
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(updated_content)
        print_color(f"更新导入语句: {file_path}", Colors.BLUE)

def create_init_file(directory):
    """在目录中创建__init__.py文件"""
    init_file = os.path.join(directory, "__init__.py")
    if not os.path.exists(init_file):
        with open(init_file, 'w', encoding='utf-8') as f:
            f.write("# 自动生成的__init__.py文件\n")
        print_color(f"创建__init__.py: {init_file}", Colors.GREEN)

def restructure_project():
    """重组项目结构"""
    # 获取当前工作目录
    base_dir = os.getcwd()
    print_color(f"当前工作目录: {base_dir}", Colors.HEADER)
    
    # 确认是否在正确的项目目录中
    if not os.path.exists(os.path.join(base_dir, "tradingagents")) or not os.path.exists(os.path.join(base_dir, "web_app.py")):
        print_color("错误: 请在TradingAgents-crypto项目根目录中运行此脚本", Colors.FAIL)
        sys.exit(1)
    
    # 创建新的目录结构
    print_color("\n=== 创建新的目录结构 ===", Colors.HEADER)
    
    # 核心模块目录
    create_directory(os.path.join(base_dir, "tradingagents/i18n"))
    create_directory(os.path.join(base_dir, "tradingagents/config"))
    create_directory(os.path.join(base_dir, "tradingagents/dataflows/sources"))
    create_directory(os.path.join(base_dir, "tradingagents/dataflows/cache"))
    
    # Web应用目录
    create_directory(os.path.join(base_dir, "web/api"))
    create_directory(os.path.join(base_dir, "web/static"))
    create_directory(os.path.join(base_dir, "web/templates"))
    
    # 其他目录
    create_directory(os.path.join(base_dir, "docs/images"))
    create_directory(os.path.join(base_dir, "tests"))
    create_directory(os.path.join(base_dir, "scripts"))
    
    # 创建__init__.py文件
    print_color("\n=== 创建__init__.py文件 ===", Colors.HEADER)
    create_init_file(os.path.join(base_dir, "tradingagents/i18n"))
    create_init_file(os.path.join(base_dir, "tradingagents/config"))
    create_init_file(os.path.join(base_dir, "tradingagents/dataflows/sources"))
    create_init_file(os.path.join(base_dir, "web"))
    create_init_file(os.path.join(base_dir, "web/api"))
    create_init_file(os.path.join(base_dir, "tests"))
    
    # 移动文件
    print_color("\n=== 移动文件 ===", Colors.HEADER)
    
    # 移动i18n相关文件
    print_color("\n移动i18n相关文件:", Colors.HEADER)
    i18n_content = """# 从原始i18n.py文件迁移
from .en import translations as en_translations
from .zh import translations as zh_translations

# 默认语言
current_language = "en"

def set_language(lang):
    \"\"\"Set the current language\"\"\"
    global current_language
    if lang in ["en", "zh"]:
        current_language = lang
    else:
        raise ValueError(f"Unsupported language: {lang}")

def get_text(section, key):
    \"\"\"Get translated text for a key\"\"\"
    try:
        if current_language == "en":
            return en_translations[section][key]
        else:
            return zh_translations[section][key]
    except KeyError:
        # Fallback to English if translation is missing
        try:
            return en_translations[section][key]
        except KeyError:
            return f"[Missing translation: {section}.{key}]"

def get_prompt(prompt_name, **kwargs):
    \"\"\"Get translated prompt with variable substitution\"\"\"
    try:
        if current_language == "en":
            prompt_template = en_translations["prompts"][prompt_name]
        else:
            prompt_template = zh_translations["prompts"][prompt_name]
        return prompt_template.format(**kwargs)
    except KeyError:
        # Fallback to English if translation is missing
        try:
            prompt_template = en_translations["prompts"][prompt_name]
            return prompt_template.format(**kwargs)
        except KeyError:
            return f"[Missing prompt: {prompt_name}]"
"""
    
    with open(os.path.join(base_dir, "tradingagents/i18n/__init__.py"), 'w', encoding='utf-8') as f:
        f.write(i18n_content)
    
    # 提取英文翻译
    if os.path.exists(os.path.join(base_dir, "tradingagents/i18n.py")):
        with open(os.path.join(base_dir, "tradingagents/i18n.py"), 'r', encoding='utf-8') as f:
            i18n_content = f.read()
            
        # 提取英文翻译
        en_match = re.search(r'translations\s*=\s*\{(.*?)# 默认语言', i18n_content, re.DOTALL)
        if en_match:
            en_translations = f"# 英文翻译\n\ntranslations = {{\n{en_match.group(1)}}}"
            with open(os.path.join(base_dir, "tradingagents/i18n/en.py"), 'w', encoding='utf-8') as f:
                f.write(en_translations)
            print_color("创建英文翻译文件: tradingagents/i18n/en.py", Colors.GREEN)
        
        # 提取中文翻译
        zh_translations = "# 中文翻译\n\ntranslations = {\n    # 从原始i18n.py文件提取中文翻译\n}"
        with open(os.path.join(base_dir, "tradingagents/i18n/zh.py"), 'w', encoding='utf-8') as f:
            f.write(zh_translations)
        print_color("创建中文翻译文件: tradingagents/i18n/zh.py", Colors.GREEN)
    
    # 移动配置文件
    print_color("\n移动配置文件:", Colors.HEADER)
    copy_file(
        os.path.join(base_dir, "tradingagents/default_config.py"),
        os.path.join(base_dir, "tradingagents/config/default.py")
    )
    
    # 创建配置模式文件
    with open(os.path.join(base_dir, "tradingagents/config/schema.py"), 'w', encoding='utf-8') as f:
        f.write("# 配置模式定义\n\nCONFIG_SCHEMA = {\n    # 配置项定义\n}\n")
    print_color("创建配置模式文件: tradingagents/config/schema.py", Colors.GREEN)
    
    # 移动Web应用文件
    print_color("\n移动Web应用文件:", Colors.HEADER)
    copy_file(
        os.path.join(base_dir, "web_app.py"),
        os.path.join(base_dir, "web/app.py")
    )
    copy_file(
        os.path.join(base_dir, "simple_web.py"),
        os.path.join(base_dir, "web/simple.py")
    )
    copy_file(
        os.path.join(base_dir, "web_app_vercel.py"),
        os.path.join(base_dir, "web/vercel.py")
    )
    
    # 移动静态文件和模板
    if os.path.exists(os.path.join(base_dir, "static")):
        for item in os.listdir(os.path.join(base_dir, "static")):
            src = os.path.join(base_dir, "static", item)
            dst = os.path.join(base_dir, "web/static", item)
            if os.path.isfile(src):
                copy_file(src, dst)
            else:
                shutil.copytree(src, dst, dirs_exist_ok=True)
                print_color(f"复制目录: {src} -> {dst}", Colors.BLUE)
    
    if os.path.exists(os.path.join(base_dir, "templates")):
        for item in os.listdir(os.path.join(base_dir, "templates")):
            src = os.path.join(base_dir, "templates", item)
            dst = os.path.join(base_dir, "web/templates", item)
            if os.path.isfile(src):
                copy_file(src, dst)
            else:
                shutil.copytree(src, dst, dirs_exist_ok=True)
                print_color(f"复制目录: {src} -> {dst}", Colors.BLUE)
    
    # 移动文档文件
    print_color("\n移动文档文件:", Colors.HEADER)
    copy_file(
        os.path.join(base_dir, "BILINGUAL_IMPLEMENTATION_PLAN.md"),
        os.path.join(base_dir, "docs/BILINGUAL_IMPLEMENTATION_PLAN.md")
    )
    copy_file(
        os.path.join(base_dir, "CRYPTO_MODIFICATIONS.md"),
        os.path.join(base_dir, "docs/CRYPTO_MODIFICATIONS.md")
    )
    copy_file(
        os.path.join(base_dir, "VERCEL_DEPLOYMENT.md"),
        os.path.join(base_dir, "docs/VERCEL_DEPLOYMENT.md")
    )
    copy_file(
        os.path.join(base_dir, "VERCEL_TEST.md"),
        os.path.join(base_dir, "docs/VERCEL_TEST.md")
    )
    copy_file(
        os.path.join(base_dir, "FUNCTIONALITY_DESCRIPTION.md"),
        os.path.join(base_dir, "docs/FUNCTIONALITY_DESCRIPTION.md")
    )
    
    # 复制README.md
    copy_file(
        os.path.join(base_dir, "README.md"),
        os.path.join(base_dir, "docs/README.md")
    )
    
    # 移动测试文件
    print_color("\n移动测试文件:", Colors.HEADER)
    copy_file(
        os.path.join(base_dir, "test_crypto.py"),
        os.path.join(base_dir, "tests/test_crypto.py")
    )
    
    # 移动脚本文件
    print_color("\n移动脚本文件:", Colors.HEADER)
    copy_file(
        os.path.join(base_dir, "push_simple.ps1"),
        os.path.join(base_dir, "scripts/push_simple.ps1")
    )
    
    # 创建入口点文件
    print_color("\n创建入口点文件:", Colors.HEADER)
    with open(os.path.join(base_dir, "run_web.py"), 'w', encoding='utf-8') as f:
        f.write("""#!/usr/bin/env python3
\"\"\"
Web应用启动脚本
\"\"\"
from web.app import app, socketio

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=8080, debug=False, allow_unsafe_werkzeug=True)
""")
    print_color("创建Web应用启动脚本: run_web.py", Colors.GREEN)
    
    # 更新导入语句
    print_color("\n=== 更新导入语句 ===", Colors.HEADER)
    
    # 遍历所有Python文件
    for root, _, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                
                # 更新i18n导入
                update_imports(
                    file_path,
                    r'from tradingagents\.i18n import',
                    r'from tradingagents.i18n import'
                )
                
                # 更新配置导入
                update_imports(
                    file_path,
                    r'from tradingagents\.default_config import',
                    r'from tradingagents.config.default import'
                )
    
    print_color("\n=== 项目结构重组完成 ===", Colors.HEADER)
    print_color("注意: 这只是第一步重组，可能需要手动调整一些导入语句和路径引用", Colors.WARNING)
    print_color("建议在新结构上运行测试，确保功能正常工作", Colors.WARNING)

if __name__ == "__main__":
    try:
        restructure_project()
    except Exception as e:
        print_color(f"错误: {str(e)}", Colors.FAIL)
        import traceback
        traceback.print_exc()
        sys.exit(1) 