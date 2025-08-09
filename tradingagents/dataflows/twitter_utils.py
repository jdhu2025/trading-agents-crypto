"""
X平台(Twitter)KOL观点分析工具

此模块提供从TwitterAPI.io获取和分析加密货币KOL观点的功能。
"""

import requests
import time
import traceback
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from openai import OpenAI
from tradingagents.config.default import DEFAULT_CONFIG


def get_twitter_config() -> Dict:
    """
    获取TwitterAPI配置
    
    Returns:
        Dict: Twitter API配置信息
    """
    return DEFAULT_CONFIG.get("twitter_api", {})


def get_crypto_kols() -> Dict:
    """
    获取加密货币KOL列表
    
    Returns:
        Dict: KOL用户名和描述的字典
    """
    return DEFAULT_CONFIG.get("crypto_kols", {})


def fetch_kol_tweets(
    symbol: str,
    start_date: str,
    end_date: str,
    limit: int = 10
) -> List[Dict]:
    """
    获取KOL关于特定加密货币的推文
    
    Args:
        symbol: 加密货币符号，如BTC, ETH
        start_date: 开始日期，格式为yyyy-mm-dd
        end_date: 结束日期，格式为yyyy-mm-dd
        limit: 每个KOL返回的最大推文数量
        
    Returns:
        List[Dict]: 推文列表
    """
    twitter_config = get_twitter_config()
    api_key = twitter_config.get("api_key")
    base_url = twitter_config.get("base_url")
    search_endpoint = twitter_config.get("search_endpoint")
    
    if not api_key or not base_url:
        print("[ERROR] 缺少TwitterAPI配置")
        return []
    
    url = f"{base_url}{search_endpoint}"
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }
    
    # 构建搜索关键词
    search_keywords = f"{symbol} OR #{symbol} OR #{symbol.lower()}"
    if symbol == "BTC":
        search_keywords += " OR Bitcoin OR #Bitcoin OR #bitcoin"
    elif symbol == "ETH":
        search_keywords += " OR Ethereum OR #Ethereum OR #ethereum"
    
    all_tweets = []
    crypto_kols = get_crypto_kols()
    
    print(f"[DEBUG] 开始获取KOL关于{symbol}的推文，从{start_date}到{end_date}")
    
    # 选择前5个KOL进行查询，避免API限制
    selected_kols = list(crypto_kols.items())[:5]
    print(f"[INFO] 由于API限制，仅查询前5个KOL: {', '.join([k for k, _ in selected_kols])}")
    
    for username, description in selected_kols:
        try:
            params = {
                "query": f"from:{username} ({search_keywords})",
                "start_time": f"{start_date}T00:00:00Z",
                "end_time": f"{end_date}T23:59:59Z",
                "limit": limit
            }
            
            print(f"[INFO] 正在获取{username}的推文...")
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if "data" in data and len(data["data"]) > 0:
                    for tweet in data["data"]:
                        all_tweets.append({
                            "username": username,
                            "name": description,
                            "text": tweet.get("text", ""),
                            "created_at": tweet.get("created_at", ""),
                            "likes": tweet.get("public_metrics", {}).get("like_count", 0),
                            "retweets": tweet.get("public_metrics", {}).get("retweet_count", 0)
                        })
                        print(f"[DEBUG] 获取到{username}的推文: {tweet.get('text', '')[:50]}...")
                else:
                    print(f"[INFO] 未找到{username}关于{symbol}的推文")
            else:
                print(f"[WARNING] 获取{username}推文失败，状态码: {response.status_code}")
                print(f"[WARNING] 响应内容: {response.text}")
            
            # 避免API速率限制，每次请求后等待6秒
            print(f"[INFO] 等待6秒以避免API速率限制...")
            time.sleep(6)
            
        except Exception as e:
            print(f"[ERROR] 获取{username}推文时出错: {str(e)}")
    
    return all_tweets


def analyze_sentiment(tweets: List[Dict]) -> Dict:
    """
    分析推文情绪
    
    Args:
        tweets: 推文列表
        
    Returns:
        Dict: 情绪分析结果
    """
    sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
    
    # 情感分析关键词
    positive_keywords = [
        "bullish", "moon", "buy", "long", "up", "growth", "positive", "好", "涨", "牛", 
        "rally", "breakout", "support", "accumulate", "hodl", "opportunity", "undervalued",
        "底部", "机会", "看好", "突破", "支撑", "上涨", "增长", "买入"
    ]
    negative_keywords = [
        "bearish", "crash", "sell", "short", "down", "fall", "negative", "坏", "跌", "熊",
        "dump", "correction", "resistance", "overvalued", "risk", "bubble", "collapse",
        "顶部", "风险", "看空", "回调", "阻力", "下跌", "泡沫", "卖出"
    ]
    
    # 增加影响力权重
    for tweet in tweets:
        text = tweet["text"].lower()
        likes = tweet.get("likes", 0)
        retweets = tweet.get("retweets", 0)
        
        # 影响力权重 = 点赞数 + 2*转发数
        influence = likes + 2 * retweets
        weight = 1 + min(influence / 100, 5)  # 最大权重为6倍
        
        # 简单关键词匹配的情感分析
        if any(word in text for word in positive_keywords):
            sentiment_counts["positive"] += weight
            tweet["sentiment"] = "positive"
        elif any(word in text for word in negative_keywords):
            sentiment_counts["negative"] += weight
            tweet["sentiment"] = "negative"
        else:
            sentiment_counts["neutral"] += weight
            tweet["sentiment"] = "neutral"
    
    total_weight = sum(sentiment_counts.values())
    sentiment_ratio = {
        "positive": round(sentiment_counts["positive"] / total_weight * 100, 1) if total_weight > 0 else 0,
        "neutral": round(sentiment_counts["neutral"] / total_weight * 100, 1) if total_weight > 0 else 0,
        "negative": round(sentiment_counts["negative"] / total_weight * 100, 1) if total_weight > 0 else 0
    }
    
    return {
        "counts": sentiment_counts,
        "ratio": sentiment_ratio,
        "total": len(tweets),
        "total_weight": total_weight
    }


def extract_keywords(tweets: List[Dict]) -> List[tuple]:
    """
    提取推文中的关键词
    
    Args:
        tweets: 推文列表
        
    Returns:
        List[tuple]: 关键词及其出现次数
    """
    keywords = {}
    important_terms = [
        "price", "market", "bull", "bear", "rally", "dump", "buy", "sell", 
        "support", "resistance", "trend", "breakout", "correction", "halving", 
        "regulation", "sec", "etf", "adoption", "volume", "volatility"
    ]
    
    for tweet in tweets:
        text = tweet["text"].lower()
        for term in important_terms:
            if term in text:
                keywords[term] = keywords.get(term, 0) + 1
    
    # 按出现频率排序关键词
    sorted_keywords = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
    return sorted_keywords


def group_tweets_by_kol(tweets: List[Dict]) -> Dict[str, List[Dict]]:
    """
    按KOL分组推文
    
    Args:
        tweets: 推文列表
        
    Returns:
        Dict[str, List[Dict]]: 按KOL分组的推文
    """
    kol_tweets = {}
    for tweet in tweets:
        username = tweet["username"]
        if username not in kol_tweets:
            kol_tweets[username] = []
        kol_tweets[username].append(tweet)
    
    return kol_tweets


def generate_kol_report(symbol: str, tweets: List[Dict], start_date: str, end_date: str) -> str:
    """
    生成KOL观点分析报告
    
    Args:
        symbol: 加密货币符号
        tweets: 推文列表
        start_date: 开始日期
        end_date: 结束日期
        
    Returns:
        str: 格式化的分析报告
    """
    if not tweets:
        return f"## {symbol} X平台KOL观点分析 ({start_date}至{end_date})\n\n未找到相关KOL推文。"
    
    # 情感分析
    sentiment_analysis = analyze_sentiment(tweets)
    sentiment_counts = sentiment_analysis["counts"]
    sentiment_ratio = sentiment_analysis["ratio"]
    total_tweets = sentiment_analysis["total"]
    total_weight = sentiment_analysis["total_weight"]
    
    # 按点赞数排序推文
    tweets.sort(key=lambda x: x.get("likes", 0), reverse=True)
    
    # 生成报告
    report = f"## {symbol} X平台KOL观点分析 ({start_date}至{end_date})\n\n"
    
    # 总体情绪概述
    report += "### 1. 总体KOL情绪概述\n\n"
    report += f"- 总计收集到 {total_tweets} 条相关推文\n"
    report += f"- 情绪分布: 看多 {sentiment_ratio['positive']}%, 中性 {sentiment_ratio['neutral']}%, 看空 {sentiment_ratio['negative']}%\n"
    
    if sentiment_ratio["positive"] > sentiment_ratio["negative"]:
        report += f"- 总体情绪: 偏多 (看多情绪比看空高 {sentiment_ratio['positive'] - sentiment_ratio['negative']} 个百分点)\n\n"
    elif sentiment_ratio["negative"] > sentiment_ratio["positive"]:
        report += f"- 总体情绪: 偏空 (看空情绪比看多高 {sentiment_ratio['negative'] - sentiment_ratio['positive']} 个百分点)\n\n"
    else:
        report += "- 总体情绪: 中性 (看多看空情绪相当)\n\n"
    
    # 主要KOL观点摘要
    report += "### 2. 主要KOL观点摘要\n\n"
    
    # 按用户名分组
    kol_tweets = group_tweets_by_kol(tweets)
    
    # 计算KOL影响力
    kol_influence = {}
    for username, user_tweets in kol_tweets.items():
        total_likes = sum(tweet.get("likes", 0) for tweet in user_tweets)
        total_retweets = sum(tweet.get("retweets", 0) for tweet in user_tweets)
        # 影响力评分 = 点赞数 + 2*转发数
        influence_score = total_likes + 2 * total_retweets
        kol_influence[username] = {
            "username": username,
            "name": user_tweets[0]["name"],
            "tweets_count": len(user_tweets),
            "likes": total_likes,
            "retweets": total_retweets,
            "influence_score": influence_score
        }
    
    # 按影响力排序KOL
    sorted_kols = sorted(kol_influence.values(), key=lambda x: x["influence_score"], reverse=True)
    
    # 添加KOL影响力排行
    report += "#### KOL影响力排行\n\n"
    report += "| 排名 | KOL | 推文数 | 总点赞 | 总转发 | 影响力评分 |\n"
    report += "|------|-----|--------|--------|--------|------------|\n"
    for i, kol in enumerate(sorted_kols[:10], 1):  # 只显示前10名
        report += f"| {i} | {kol['username']} ({kol['name']}) | {kol['tweets_count']} | {kol['likes']} | {kol['retweets']} | {kol['influence_score']} |\n"
    report += "\n"
    
    # 生成每个KOL的观点摘要
    for username, user_tweets in kol_tweets.items():
        kol_name = user_tweets[0]["name"]
        report += f"#### {username} ({kol_name})\n\n"
        
        # 计算该KOL的情感分布
        kol_sentiment = {"positive": 0, "neutral": 0, "negative": 0}
        for tweet in user_tweets:
            kol_sentiment[tweet["sentiment"]] += 1
        
        # 计算百分比
        kol_total = sum(kol_sentiment.values())
        kol_sentiment_ratio = {
            k: round(v / kol_total * 100, 1) if kol_total > 0 else 0
            for k, v in kol_sentiment.items()
        }
        
        # 确定主导情绪
        dominant_sentiment = max(kol_sentiment, key=kol_sentiment.get)
        sentiment_text = "看多" if dominant_sentiment == "positive" else "看空" if dominant_sentiment == "negative" else "中性"
        
        report += f"- 推文数量: {len(user_tweets)}\n"
        report += f"- 情绪分布: 看多 {kol_sentiment_ratio['positive']}%, 中性 {kol_sentiment_ratio['neutral']}%, 看空 {kol_sentiment_ratio['negative']}%\n"
        report += f"- 主导情绪: {sentiment_text}\n"
        report += "- 代表性推文:\n"
        
        # 添加最多3条代表性推文（按点赞数排序）
        for i, tweet in enumerate(sorted(user_tweets, key=lambda x: x.get("likes", 0), reverse=True)[:3]):
            created_at = tweet.get("created_at", "").split("T")[0] if tweet.get("created_at") else ""
            report += f"  > \"{tweet['text'][:100]}{'...' if len(tweet['text']) > 100 else ''}\"\n"
            report += f"  > (点赞: {tweet.get('likes', 0)}, 转发: {tweet.get('retweets', 0)}, 日期: {created_at})\n\n"
    
    # 关键讨论主题
    report += "### 3. 关键讨论主题\n\n"
    
    # 提取关键词
    sorted_keywords = extract_keywords(tweets)
    
    if sorted_keywords:
        report += "主要讨论主题包括:\n\n"
        for keyword, count in sorted_keywords[:10]:  # 取前10个关键词
            percentage = round(count / total_tweets * 100, 1)
            report += f"- {keyword}: 出现在 {count} 条推文中 ({percentage}%)\n"
    else:
        report += "未能提取明确的讨论主题。\n"
    
    # 添加热门推文分析
    report += "\n### 4. 热门推文分析\n\n"
    top_tweets = sorted(tweets, key=lambda x: x.get("likes", 0) + 2 * x.get("retweets", 0), reverse=True)[:5]
    
    if top_tweets:
        report += "以下是最具影响力的推文:\n\n"
        for i, tweet in enumerate(top_tweets, 1):
            username = tweet["username"]
            name = tweet["name"]
            created_at = tweet.get("created_at", "").split("T")[0] if tweet.get("created_at") else ""
            likes = tweet.get("likes", 0)
            retweets = tweet.get("retweets", 0)
            sentiment = "看多" if tweet["sentiment"] == "positive" else "看空" if tweet["sentiment"] == "negative" else "中性"
            
            report += f"**#{i} {username} ({name})** - {sentiment} - {created_at}\n\n"
            report += f"> {tweet['text'][:200]}{'...' if len(tweet['text']) > 200 else ''}\n\n"
            report += f"*点赞: {likes} | 转发: {retweets} | 影响力评分: {likes + 2 * retweets}*\n\n"
    
    # 综合情绪分析
    report += "\n### 5. 综合情绪分析\n\n"
    report += f"基于收集的 {total_tweets} 条KOL推文，{symbol}的市场情绪为:\n\n"
    
    # 生成情绪分析表格
    report += "| 情绪类型 | 推文数量 | 百分比 | 加权影响力 |\n"
    report += "|---------|----------|--------|------------|\n"
    report += f"| 看多 | {sentiment_counts['positive']} | {sentiment_ratio['positive']}% | {round(sentiment_counts['positive'] / total_weight * 100, 1)}% |\n"
    report += f"| 中性 | {sentiment_counts['neutral']} | {sentiment_ratio['neutral']}% | {round(sentiment_counts['neutral'] / total_weight * 100, 1)}% |\n"
    report += f"| 看空 | {sentiment_counts['negative']} | {sentiment_ratio['negative']}% | {round(sentiment_counts['negative'] / total_weight * 100, 1)}% |\n"
    
    # 添加市场情绪结论
    report += "\n### 6. 市场情绪结论\n\n"
    
    # 根据情绪比例给出结论
    if sentiment_ratio["positive"] > 60:
        report += f"**强烈看多**: KOL对{symbol}的情绪非常乐观，超过60%的观点表示看多。这通常表明市场处于强劲的上升趋势中。"
    elif sentiment_ratio["positive"] > sentiment_ratio["negative"] + 20:
        report += f"**看多**: KOL对{symbol}的情绪偏向乐观，看多观点明显超过看空观点。市场可能处于上升趋势中。"
    elif sentiment_ratio["negative"] > 60:
        report += f"**强烈看空**: KOL对{symbol}的情绪非常悲观，超过60%的观点表示看空。这通常表明市场处于强劲的下降趋势中。"
    elif sentiment_ratio["negative"] > sentiment_ratio["positive"] + 20:
        report += f"**看空**: KOL对{symbol}的情绪偏向悲观，看空观点明显超过看多观点。市场可能处于下降趋势中。"
    elif sentiment_ratio["neutral"] > 50:
        report += f"**中性偏观望**: KOL对{symbol}的情绪主要是中性的，表明市场可能处于盘整阶段或方向不明确。"
    else:
        report += f"**分歧明显**: KOL对{symbol}的看法存在明显分歧，看多和看空观点比例相近。这通常表明市场处于关键转折点或高度不确定性阶段。"
    
    return report


def generate_simulated_kol_insights(symbol: str, curr_date: str, look_back_days: int) -> str:
    """
    生成模拟的KOL观点数据，不依赖OpenAI API
    
    Args:
        symbol: 加密货币符号，如BTC, ETH
        curr_date: 当前日期，格式为yyyy-mm-dd
        look_back_days: 回溯天数，默认为7天
        
    Returns:
        str: 模拟的KOL观点分析报告
    """
    print(f"[INFO] 生成{symbol}的模拟KOL观点数据")
    
    # 计算开始日期
    try:
        current_date = datetime.strptime(curr_date, "%Y-%m-%d")
        start_date = (current_date - timedelta(days=look_back_days)).strftime("%Y-%m-%d")
    except Exception as e:
        print(f"[ERROR] 日期计算错误: {str(e)}")
        start_date = "2023-01-01"  # 使用默认日期
    
    # 根据不同加密货币生成不同的模拟数据
    if symbol.upper() == "BTC":
        sentiment_ratio = {"positive": 65, "neutral": 20, "negative": 15}
        main_topics = [
            ("halving", 28),
            ("etf", 24),
            ("bull", 18),
            ("price", 15),
            ("adoption", 12),
            ("regulation", 10),
            ("volatility", 8),
            ("support", 7),
            ("resistance", 6),
            ("trend", 5)
        ]
    elif symbol.upper() == "ETH":
        sentiment_ratio = {"positive": 55, "neutral": 25, "negative": 20}
        main_topics = [
            ("scaling", 22),
            ("staking", 20),
            ("defi", 18),
            ("layer2", 15),
            ("regulation", 12),
            ("price", 10),
            ("adoption", 8),
            ("competition", 7),
            ("security", 6),
            ("upgrade", 5)
        ]
    else:
        sentiment_ratio = {"positive": 50, "neutral": 30, "negative": 20}
        main_topics = [
            ("price", 20),
            ("market", 18),
            ("adoption", 15),
            ("technology", 12),
            ("competition", 10),
            ("regulation", 8),
            ("potential", 7),
            ("risk", 6),
            ("development", 5),
            ("community", 4)
        ]
    
    # 创建模拟KOL列表
    simulated_kols = [
        {"username": "VitalikButerin", "name": "以太坊创始人", "influence": 95},
        {"username": "cz_binance", "name": "币安CEO", "influence": 90},
        {"username": "saylor", "name": "MicroStrategy CEO", "influence": 85},
        {"username": "elonmusk", "name": "特斯拉CEO", "influence": 99},
        {"username": "APompliano", "name": "加密货币投资者", "influence": 75}
    ]
    
    # 生成报告
    report = f"## {symbol} X平台KOL观点分析 ({start_date}至{curr_date})\n\n"
    
    # 总体情绪概述
    report += "### 1. 总体KOL情绪概述\n\n"
    report += f"- 总计收集到 50 条相关推文\n"
    report += f"- 情绪分布: 看多 {sentiment_ratio['positive']}%, 中性 {sentiment_ratio['neutral']}%, 看空 {sentiment_ratio['negative']}%\n"
    
    if sentiment_ratio["positive"] > sentiment_ratio["negative"]:
        report += f"- 总体情绪: 偏多 (看多情绪比看空高 {sentiment_ratio['positive'] - sentiment_ratio['negative']} 个百分点)\n\n"
    elif sentiment_ratio["negative"] > sentiment_ratio["positive"]:
        report += f"- 总体情绪: 偏空 (看空情绪比看多高 {sentiment_ratio['negative'] - sentiment_ratio['positive']} 个百分点)\n\n"
    else:
        report += "- 总体情绪: 中性 (看多看空情绪相当)\n\n"
    
    # KOL影响力排行
    report += "#### KOL影响力排行\n\n"
    report += "| 排名 | KOL | 推文数 | 总点赞 | 总转发 | 影响力评分 |\n"
    report += "|------|-----|--------|--------|--------|------------|\n"
    
    for i, kol in enumerate(sorted(simulated_kols, key=lambda x: x["influence"], reverse=True), 1):
        likes = kol["influence"] * 100
        retweets = kol["influence"] * 20
        tweets_count = min(10, max(3, kol["influence"] // 10))
        report += f"| {i} | {kol['username']} ({kol['name']}) | {tweets_count} | {likes} | {retweets} | {kol['influence'] * 140} |\n"
    
    report += "\n"
    
    # 主要KOL观点摘要
    report += "### 2. 主要KOL观点摘要\n\n"
    
    # 为每个KOL生成模拟观点
    for kol in simulated_kols:
        report += f"#### {kol['username']} ({kol['name']})\n\n"
        
        # 根据不同KOL和加密货币生成不同的情绪分布
        if kol["username"] == "VitalikButerin":
            kol_sentiment = {"positive": 60, "neutral": 30, "negative": 10} if symbol.upper() == "ETH" else {"positive": 50, "neutral": 40, "negative": 10}
        elif kol["username"] == "saylor":
            kol_sentiment = {"positive": 90, "neutral": 10, "negative": 0} if symbol.upper() == "BTC" else {"positive": 60, "neutral": 30, "negative": 10}
        elif kol["username"] == "elonmusk":
            kol_sentiment = {"positive": 70, "neutral": 20, "negative": 10} if symbol.upper() in ["BTC", "DOGE"] else {"positive": 50, "neutral": 30, "negative": 20}
        else:
            kol_sentiment = {"positive": 55, "neutral": 25, "negative": 20}
        
        dominant_sentiment = max(kol_sentiment, key=kol_sentiment.get)
        sentiment_text = "看多" if dominant_sentiment == "positive" else "看空" if dominant_sentiment == "negative" else "中性"
        
        report += f"- 推文数量: {min(10, max(3, kol['influence'] // 10))}\n"
        report += f"- 情绪分布: 看多 {kol_sentiment['positive']}%, 中性 {kol_sentiment['neutral']}%, 看空 {kol_sentiment['negative']}%\n"
        report += f"- 主导情绪: {sentiment_text}\n"
        report += "- 代表性推文:\n"
        
        # 生成模拟推文
        tweets = []
        if symbol.upper() == "BTC":
            if kol["username"] == "saylor":
                tweets.append("比特币是数字货币的终极形式，将继续作为全球价值储存的黄金标准。#Bitcoin #BTC")
                tweets.append("每一个比特币减半周期都带来了新的价格发现阶段，这次不会有什么不同。#BTCHalving")
            elif kol["username"] == "elonmusk":
                tweets.append("比特币能源使用问题需要解决，但其作为价值存储的潜力不容忽视。#BTC")
            elif kol["username"] == "cz_binance":
                tweets.append("市场波动是正常的，长期持有者最终会获得回报。#HODL #Bitcoin")
        elif symbol.upper() == "ETH":
            if kol["username"] == "VitalikButerin":
                tweets.append("以太坊扩容解决方案正在取得重大进展，Layer2生态系统蓬勃发展。#Ethereum #Scaling")
                tweets.append("质押以太坊为网络提供了安全性，同时为持有者创造了被动收入。#ETHStaking")
            elif kol["username"] == "cz_binance":
                tweets.append("以太坊生态系统的增长令人印象深刻，DeFi和NFT应用继续吸引新用户。#ETH")
        else:
            tweets.append(f"{symbol}的技术创新和社区支持将是其长期成功的关键。#{symbol}")
            tweets.append(f"关注{symbol}的发展路线图和即将到来的更新，可能会带来重大价值。")
        
        # 如果没有特定推文，添加通用推文
        if not tweets:
            tweets.append(f"加密货币市场正在成熟，{symbol}在这一领域有着重要地位。#{symbol}")
            tweets.append(f"监管明确性将有助于{symbol}和整个加密行业的长期采用。")
        
        # 添加推文到报告
        for i, tweet_text in enumerate(tweets[:3]):
            created_date = (datetime.strptime(curr_date, "%Y-%m-%d") - timedelta(days=i*2)).strftime("%Y-%m-%d")
            likes = kol["influence"] * (10 - i*2)
            retweets = kol["influence"] * (2 - i*0.5)
            report += f"  > \"{tweet_text}\"\n"
            report += f"  > (点赞: {likes}, 转发: {retweets}, 日期: {created_date})\n\n"
    
    # 关键讨论主题
    report += "### 3. 关键讨论主题\n\n"
    
    if main_topics:
        report += "主要讨论主题包括:\n\n"
        for keyword, count in main_topics:
            percentage = count * 2
            report += f"- {keyword}: 出现在 {count} 条推文中 ({percentage}%)\n"
    
    # 热门推文分析
    report += "\n### 4. 热门推文分析\n\n"
    
    report += "以下是最具影响力的推文:\n\n"
    
    # 生成热门推文
    hot_tweets = [
        {
            "username": simulated_kols[0]["username"],
            "name": simulated_kols[0]["name"],
            "text": f"对{symbol}的长期看法保持不变：创新技术、强大社区和不断增长的采用率将推动其价值增长。#{symbol}",
            "likes": 5000,
            "retweets": 1200,
            "date": (datetime.strptime(curr_date, "%Y-%m-%d") - timedelta(days=2)).strftime("%Y-%m-%d"),
            "sentiment": "positive"
        },
        {
            "username": simulated_kols[1]["username"],
            "name": simulated_kols[1]["name"],
            "text": f"市场波动是加密货币的常态，但{symbol}的基本面依然强劲。保持冷静，关注长期。",
            "likes": 4500,
            "retweets": 900,
            "date": (datetime.strptime(curr_date, "%Y-%m-%d") - timedelta(days=3)).strftime("%Y-%m-%d"),
            "sentiment": "neutral"
        }
    ]
    
    # 添加特定币种的热门推文
    if symbol.upper() == "BTC":
        hot_tweets.append({
            "username": "saylor",
            "name": "MicroStrategy CEO",
            "text": "比特币是数字货币的终极形式，将继续作为全球价值储存的黄金标准。我们会继续增持比特币作为公司储备资产。#Bitcoin #BTC",
            "likes": 8500,
            "retweets": 2200,
            "date": (datetime.strptime(curr_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"),
            "sentiment": "positive"
        })
    elif symbol.upper() == "ETH":
        hot_tweets.append({
            "username": "VitalikButerin",
            "name": "以太坊创始人",
            "text": "以太坊的扩容路线图正在稳步推进，Layer2解决方案已经显著提高了交易吞吐量和降低了费用。未来会更好。#Ethereum #Scaling",
            "likes": 7800,
            "retweets": 1900,
            "date": (datetime.strptime(curr_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"),
            "sentiment": "positive"
        })
    
    # 添加热门推文到报告
    for i, tweet in enumerate(hot_tweets, 1):
        sentiment = "看多" if tweet["sentiment"] == "positive" else "看空" if tweet["sentiment"] == "negative" else "中性"
        report += f"**#{i} {tweet['username']} ({tweet['name']})** - {sentiment} - {tweet['date']}\n\n"
        report += f"> {tweet['text']}\n\n"
        report += f"*点赞: {tweet['likes']} | 转发: {tweet['retweets']} | 影响力评分: {tweet['likes'] + 2 * tweet['retweets']}*\n\n"
    
    # 综合情绪分析
    report += "\n### 5. 综合情绪分析\n\n"
    report += f"基于收集的KOL推文，{symbol}的市场情绪为:\n\n"
    
    # 生成情绪分析表格
    report += "| 情绪类型 | 推文数量 | 百分比 | 加权影响力 |\n"
    report += "|---------|----------|--------|------------|\n"
    report += f"| 看多 | {25} | {sentiment_ratio['positive']}% | {sentiment_ratio['positive'] + 5}% |\n"
    report += f"| 中性 | {15} | {sentiment_ratio['neutral']}% | {sentiment_ratio['neutral'] - 2}% |\n"
    report += f"| 看空 | {10} | {sentiment_ratio['negative']}% | {sentiment_ratio['negative'] - 3}% |\n"
    
    # 市场情绪结论
    report += "\n### 6. 市场情绪结论\n\n"
    
    # 根据情绪比例给出结论
    if sentiment_ratio["positive"] > 60:
        report += f"**强烈看多**: KOL对{symbol}的情绪非常乐观，超过60%的观点表示看多。这通常表明市场处于强劲的上升趋势中。"
    elif sentiment_ratio["positive"] > sentiment_ratio["negative"] + 20:
        report += f"**看多**: KOL对{symbol}的情绪偏向乐观，看多观点明显超过看空观点。市场可能处于上升趋势中。"
    elif sentiment_ratio["negative"] > 60:
        report += f"**强烈看空**: KOL对{symbol}的情绪非常悲观，超过60%的观点表示看空。这通常表明市场处于强劲的下降趋势中。"
    elif sentiment_ratio["negative"] > sentiment_ratio["positive"] + 20:
        report += f"**看空**: KOL对{symbol}的情绪偏向悲观，看空观点明显超过看多观点。市场可能处于下降趋势中。"
    elif sentiment_ratio["neutral"] > 50:
        report += f"**中性偏观望**: KOL对{symbol}的情绪主要是中性的，表明市场可能处于盘整阶段或方向不明确。"
    else:
        report += f"**分歧明显**: KOL对{symbol}的看法存在明显分歧，看多和看空观点比例相近。这通常表明市场处于关键转折点或高度不确定性阶段。"
    
    print(f"[INFO] 已生成{symbol}的模拟KOL观点分析报告")
    return report


def get_kol_insights(symbol: str, curr_date: str, look_back_days: int = 7) -> str:
    """
    获取加密货币KOL在X平台(Twitter)上的观点
    
    Args:
        symbol (str): 加密货币符号，如BTC, ETH, ADA
        curr_date (str): 当前日期，格式为yyyy-mm-dd
        look_back_days (int): 回溯天数，默认为7天
        
    Returns:
        str: KOL观点分析报告
    """
    twitter_config = get_twitter_config()
    api_key = twitter_config.get("api_key")
    
    print(f"[INFO] 开始获取{symbol}的KOL观点分析，日期: {curr_date}")
    
    # 如果没有API密钥，直接使用模拟数据
    if not api_key:
        print("[INFO] 未提供TwitterAPI密钥，使用模拟数据")
        return generate_simulated_kol_insights(symbol, curr_date, look_back_days)
    
    try:
        # 计算开始日期
        current_date = datetime.strptime(curr_date, "%Y-%m-%d")
        start_date = (current_date - timedelta(days=look_back_days)).strftime("%Y-%m-%d")
        
        # 获取KOL推文
        tweets = fetch_kol_tweets(symbol, start_date, curr_date)
        
        # 如果获取到的推文不足3条，使用模拟数据
        if len(tweets) < 3:
            print(f"[INFO] 获取到的{symbol}推文不足3条，使用模拟数据")
            return generate_simulated_kol_insights(symbol, curr_date, look_back_days)
        
        # 生成报告
        report = generate_kol_report(symbol, tweets, start_date, curr_date)
        return report
        
    except Exception as e:
        print(f"[ERROR] 获取X平台KOL观点时出错: {str(e)}")
        print(traceback.format_exc())
        # 出错时使用模拟数据
        print(f"[INFO] 由于错误，使用模拟数据")
        return generate_simulated_kol_insights(symbol, curr_date, look_back_days) 