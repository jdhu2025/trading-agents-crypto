# TradingAgents-Crypto 项目结构

本文档描述了TradingAgents-Crypto项目的文件结构和组织方式。

## 目录结构

```
TradingAgents-crypto/
│
├── tradingagents/                # 核心代码包
│   ├── agents/                   # 智能体模块
│   │   ├── analysts/            # 分析师智能体
│   │   ├── researchers/         # 研究员智能体
│   │   ├── managers/            # 管理者智能体
│   │   ├── risk_mgmt/           # 风险管理智能体
│   │   ├── trader/              # 交易员智能体
│   │   └── utils/               # 智能体工具类
│   │
│   ├── dataflows/               # 数据流模块
│   │   ├── cache/               # 数据缓存
│   │   ├── sources/             # 数据源实现
│   │   ├── interface.py         # 数据接口
│   │   └── utils.py             # 数据工具
│   │
│   ├── graph/                   # 图结构模块
│   │   ├── trading_graph.py     # 交易图主类
│   │   ├── setup.py             # 图设置
│   │   ├── propagation.py       # 状态传播
│   │   ├── reflection.py        # 反思机制
│   │   └── signal_processing.py # 信号处理
│   │
│   ├── i18n/                    # 国际化模块
│   │   ├── __init__.py          # 国际化核心功能
│   │   ├── en.py                # 英文翻译
│   │   └── zh.py                # 中文翻译
│   │
│   └── config/                  # 配置模块
│       ├── default.py           # 默认配置
│       └── schema.py            # 配置模式
│
├── web/                         # Web应用模块
│   ├── app.py                   # 主Web应用
│   ├── simple.py                # 简化Web应用
│   ├── vercel.py                # Vercel部署应用
│   ├── api/                     # API端点
│   ├── static/                  # 静态资源
│   └── templates/               # HTML模板
│
├── cli/                         # 命令行界面
│   ├── main.py                  # CLI主入口
│   ├── models.py                # CLI模型
│   ├── utils.py                 # CLI工具
│   └── static/                  # CLI静态资源
│
├── data/                        # 数据目录
│   ├── finnhub_data/            # Finnhub数据
│   └── reddit_data/             # Reddit数据
│
├── tests/                       # 测试目录
│   └── test_crypto.py           # 加密货币测试
│
├── docs/                        # 文档目录
│   ├── FUNCTIONALITY_DESCRIPTION.md  # 功能描述
│   ├── CRYPTO_MODIFICATIONS.md  # 加密货币修改
│   ├── BILINGUAL_IMPLEMENTATION_PLAN.md  # 双语实现计划
│   ├── VERCEL_DEPLOYMENT.md     # Vercel部署指南
│   └── images/                  # 文档图片
│
├── scripts/                     # 脚本目录
│   └── push_simple.ps1          # 部署脚本
│
├── results/                     # 结果输出目录
│
├── main.py                      # 主入口点
├── run_web.py                   # Web应用启动脚本
├── requirements.txt             # 主要依赖
├── requirements_web.txt         # Web应用依赖
├── requirements_vercel.txt      # Vercel部署依赖
├── Dockerfile                   # Docker配置
└── README.md                    # 项目说明
```

## 主要模块说明

### 1. 核心代码 (tradingagents/)

- **agents/**: 包含所有智能体实现
  - **analysts/**: 市场、新闻、社交媒体和基本面分析师
  - **researchers/**: 多头和空头研究员
  - **managers/**: 研究经理
  - **risk_mgmt/**: 风险管理智能体
  - **trader/**: 交易员智能体
  - **utils/**: 智能体共用工具类

- **dataflows/**: 数据获取和处理
  - **sources/**: 各数据源的实现（CoinGecko, Finnhub, Reddit等）
  - **cache/**: 数据缓存
  - **interface.py**: 统一数据接口
  - **utils.py**: 数据处理工具

- **graph/**: LangGraph图结构
  - **trading_graph.py**: 主图结构定义
  - **setup.py**: 图设置和初始化
  - **propagation.py**: 状态传播
  - **reflection.py**: 反思机制
  - **signal_processing.py**: 信号处理

- **i18n/**: 国际化支持
  - **__init__.py**: 核心国际化功能
  - **en.py**: 英文翻译
  - **zh.py**: 中文翻译

- **config/**: 配置管理
  - **default.py**: 默认配置
  - **schema.py**: 配置模式定义

### 2. Web应用 (web/)

- **app.py**: 主Web应用
- **simple.py**: 简化Web应用
- **vercel.py**: Vercel部署应用
- **api/**: API端点
- **static/**: 静态资源
- **templates/**: HTML模板

### 3. 命令行界面 (cli/)

- **main.py**: CLI主入口
- **models.py**: CLI模型
- **utils.py**: CLI工具
- **static/**: CLI静态资源

### 4. 其他目录

- **data/**: 数据存储
- **tests/**: 测试代码
- **docs/**: 项目文档
- **scripts/**: 工具脚本
- **results/**: 分析结果输出

## 入口点

- **main.py**: 主程序入口点
- **run_web.py**: Web应用启动脚本

## 配置文件

- **requirements.txt**: 主要依赖
- **requirements_web.txt**: Web应用依赖
- **requirements_vercel.txt**: Vercel部署依赖
- **Dockerfile**: Docker配置 