#!/usr/bin/env python3
"""
Web应用启动脚本
"""
import os
import logging
import sys
import traceback

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('app.log')
    ]
)
logger = logging.getLogger('tradingagents')

try:
    # 检查API密钥环境变量
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        logger.warning("OPENAI_API_KEY 环境变量未设置，将尝试从配置文件加载")
    else:
        logger.info("OPENAI_API_KEY 环境变量已设置")
    
    # 导入应用
    from web.app import app, socketio
    
    if __name__ == "__main__":
        try:
            logger.info("启动Web应用服务器...")
            socketio.run(app, host="0.0.0.0", port=8080, debug=False, allow_unsafe_werkzeug=True)
        except KeyboardInterrupt:
            logger.info("服务器被手动停止")
        except Exception as e:
            logger.error(f"服务器运行时出错: {str(e)}")
            logger.error(traceback.format_exc())
            sys.exit(1)
except Exception as e:
    print(f"启动应用时出错: {str(e)}")
    print(traceback.format_exc())
    sys.exit(1)
