# TradingAgents-Crypto 项目结构优化建议

## 当前问题

1. 目录组织不够清晰，有些文件散落在根目录
2. 文档文件与代码混合
3. 多个web应用相关文件散落在根目录
4. 测试文件与主代码混合
5. 配置文件散落在不同位置

## 优化后的文件结构

```
TradingAgents-crypto/
│
├── tradingagents/                # 核心代码包
│   ├── __init__.py
│   ├── agents/                   # 智能体模块
│   │   ├── __init__.py
│   │   ├── analysts/            # 分析师智能体
│   │   ├── researchers/         # 研究员智能体
│   │   ├── managers/            # 管理者智能体
│   │   ├── risk_mgmt/           # 风险管理智能体
│   │   ├── trader/              # 交易员智能体
│   │   └── utils/               # 智能体工具类
│   │
│   ├── dataflows/               # 数据流模块
│   │   ├── __init__.py
│   │   ├── cache/               # 数据缓存（原data_cache）
│   │   ├── sources/             # 数据源实现
│   │   │   ├── __init__.py
│   │   │   ├── coingecko.py     # CoinGecko数据源
│   │   │   ├── finnhub.py       # Finnhub数据源
│   │   │   ├── reddit.py        # Reddit数据源
│   │   │   ├── yahoo.py         # Yahoo Finance数据源
│   │   │   └── ...
│   │   ├── interface.py         # 数据接口
│   │   └── utils.py             # 数据工具
│   │
│   ├── graph/                   # 图结构模块
│   │   ├── __init__.py
│   │   ├── trading_graph.py     # 交易图主类
│   │   ├── setup.py             # 图设置
│   │   ├── propagation.py       # 状态传播
│   │   ├── reflection.py        # 反思机制
│   │   └── ...
│   │
│   ├── i18n/                    # 国际化模块
│   │   ├── __init__.py
│   │   ├── en.py                # 英文翻译
│   │   ├── zh.py                # 中文翻译
│   │   └── utils.py             # 国际化工具
│   │
│   └── config/                  # 配置模块
│       ├── __init__.py
│       ├── default.py           # 默认配置
│       └── schema.py            # 配置模式
│
├── web/                         # Web应用模块
│   ├── __init__.py
│   ├── app.py                   # 主Web应用（原web_app.py）
│   ├── simple.py                # 简化Web应用（原simple_web.py）
│   ├── vercel.py                # Vercel部署应用（原web_app_vercel.py）
│   ├── api/                     # API端点
│   │   ├── __init__.py
│   │   └── routes.py            # API路由
│   ├── static/                  # 静态资源
│   └── templates/               # HTML模板
│
├── cli/                         # 命令行界面
│   ├── __init__.py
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
│   ├── __init__.py
│   ├── test_crypto.py           # 加密货币测试
│   └── ...
│
├── docs/                        # 文档目录
│   ├── README.md                # 项目概述
│   ├── FUNCTIONALITY_DESCRIPTION.md  # 功能描述
│   ├── CRYPTO_MODIFICATIONS.md  # 加密货币修改
│   ├── BILINGUAL_IMPLEMENTATION_PLAN.md  # 双语实现计划
│   ├── VERCEL_DEPLOYMENT.md     # Vercel部署指南
│   └── images/                  # 文档图片
│
├── scripts/                     # 脚本目录
│   ├── push_simple.ps1          # 部署脚本
│   └── ...
│
├── results/                     # 结果输出目录
│
├── main.py                      # 主入口点
├── run_web.py                   # Web应用启动脚本
├── requirements.txt             # 主要依赖
├── requirements_web.txt         # Web应用依赖
├── requirements_vercel.txt      # Vercel部署依赖
├── Dockerfile                   # Docker配置
├── .gitignore                   # Git忽略文件
├── LICENSE                      # 许可证
└── README.md                    # 项目说明
```

## 主要变更说明

### 1. 核心代码组织

- **tradingagents/** 包含所有核心功能代码
  - 将智能体按类型分组到不同子目录
  - 数据流模块重组，将各数据源实现分离到单独文件
  - 新增i18n模块，更好地组织国际化内容
  - 新增config模块，集中管理配置

### 2. Web应用整合

- 创建专门的 **web/** 目录
- 将所有web相关文件（web_app.py, simple_web.py, web_app_vercel.py）移入并重命名
- 保持API、静态资源和模板的组织结构

### 3. 文档集中管理

- 创建 **docs/** 目录，集中存放所有文档文件
- 包括README、功能描述、部署指南等

### 4. 测试与脚本分离

- 创建专门的 **tests/** 目录
- 创建 **scripts/** 目录存放工具脚本

### 5. 入口点简化

- 保留 **main.py** 作为主入口点
- 添加 **run_web.py** 作为Web应用启动脚本

## 迁移步骤

1. 创建新的目录结构
2. 移动文件到新位置，保持内容不变
3. 更新导入语句以反映新的文件路径
4. 更新配置文件中的路径引用
5. 测试确保功能正常工作

## 注意事项

- 确保更新所有相对导入路径
- 保持配置文件中的路径引用一致性
- 测试每个组件以确保功能正常
- 更新文档以反映新的文件结构 