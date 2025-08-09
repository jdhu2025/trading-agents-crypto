from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
import datetime
import json
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional
import os
import re

from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.config.default import DEFAULT_CONFIG
from tradingagents.i18n import set_language, get_text, current_language

# Security utility for safe logging
def safe_log_config(config: Dict) -> Dict:
    """Create a safe version of config for logging without sensitive information"""
    safe_config = config.copy()
    
    # Hide all potential sensitive keys
    sensitive_keys = ['api_key', 'API_KEY', 'openai_api_key', 'anthropic_api_key', 'google_api_key', 'secret_key', 'password']
    for sensitive_key in sensitive_keys:
        if sensitive_key in safe_config:
            safe_config[sensitive_key] = '***HIDDEN***'
    return safe_config

def safe_error_traceback(traceback_str: str) -> str:
    """Create a safe version of traceback without sensitive information"""
    
    # Replace potential API keys in traceback
    # Pattern for common API key formats
    patterns = [
        r'sk-proj-[a-zA-Z0-9_-]+',  # OpenAI project keys
        r'sk-[a-zA-Z0-9_-]{20,}',   # OpenAI keys
        r'AIza[a-zA-Z0-9_-]{35}',   # Google API keys
        r'ya29\.[a-zA-Z0-9_-]+',    # Google OAuth tokens
        r'xoxb-[a-zA-Z0-9-]+',      # Slack bot tokens
        r'[a-zA-Z0-9_-]{32,}',      # Generic long strings that might be keys
    ]
    
    safe_traceback = traceback_str
    for pattern in patterns:
        safe_traceback = re.sub(pattern, '***HIDDEN_API_KEY***', safe_traceback)
    
    return safe_traceback

def is_production() -> bool:
    """Check if running in production environment"""
    return os.environ.get('ENVIRONMENT', '').lower() == 'production'

app = Flask(__name__)
# Use environment variable for SECRET_KEY in production, fallback for development
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global storage for analysis sessions
analysis_sessions = {}

class WebMessageBuffer:
    def __init__(self, session_id):
        self.session_id = session_id
        self.messages = []
        self.tool_calls = []
        self.agent_status = {
            "Market Analyst": "pending",
            "Social Analyst": "pending", 
            "News Analyst": "pending",
            "Fundamentals Analyst": "pending",
            "Bull Researcher": "pending",
            "Bear Researcher": "pending",
            "Research Manager": "pending",
            "Trader": "pending",
            "Risky Analyst": "pending",
            "Neutral Analyst": "pending",
            "Safe Analyst": "pending",
            "Portfolio Manager": "pending",
        }
        self.report_sections = {
            "market_report": None,
            "sentiment_report": None,
            "news_report": None,
            "fundamentals_report": None,
            "investment_plan": None,
            "trader_investment_plan": None,
            "final_trade_decision": None,
        }
        self.current_step = "waiting"
        self.progress = 0
        self.config = None  # 添加配置属性

    def set_config(self, config):
        """设置配置"""
        self.config = config

    def add_message(self, message_type, content):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        message = {"timestamp": timestamp, "type": message_type, "content": content}
        self.messages.append(message)
        socketio.emit('new_message', message, room=self.session_id)

    def update_agent_status(self, agent, status):
        self.agent_status[agent] = status
        socketio.emit('agent_status_update', {
            'agent': agent, 
            'status': status
        }, room=self.session_id)

    def update_report_section(self, section_name, content):
        if section_name in self.report_sections:
            # 检查当前语言，如果是中文则翻译内容
            print(f"[DEBUG] Updating report section: {section_name}, current language: {current_language}")
            if current_language == "zh":
                from tradingagents.i18n import translate_output
                try:
                    print(f"[DEBUG] Attempting to translate {section_name}")
                    # 传递配置参数
                    content = translate_output(content, config=self.config)
                    print(f"[DEBUG] Translation completed for {section_name}")
                except Exception as e:
                    print(f"[ERROR] Failed to translate {section_name}: {str(e)}")
                    import traceback
                    print(traceback.format_exc())
                    
            self.report_sections[section_name] = content
            socketio.emit('report_update', {
                'section': section_name,
                'content': content
            }, room=self.session_id)

    def update_progress(self, progress, step):
        self.progress = progress
        self.current_step = step
        socketio.emit('progress_update', {
            'progress': progress,
            'step': step
        }, room=self.session_id)

def cleanup_session_collections(session_id):
    """Clean up ChromaDB collections for a specific session to prevent memory leaks"""
    try:
        import chromadb
        from chromadb.config import Settings
        
        client = chromadb.Client(Settings(allow_reset=True))
        collections = client.list_collections()
        
        # Remove collections that belong to this session
        for collection in collections:
            if collection.name.endswith(f"_{session_id}"):
                try:
                    client.delete_collection(name=collection.name)
                    print(f"[DEBUG] Cleaned up collection: {collection.name}")
                except Exception as e:
                    print(f"[WARNING] Failed to cleanup collection {collection.name}: {e}")
    except Exception as e:
        print(f"[WARNING] Failed to cleanup collections for session {session_id}: {e}")

@app.route('/')
def index():
    # Get language preference from query parameter or cookie
    lang = request.args.get('lang', request.cookies.get('language', 'en'))
    if lang in ['en', 'zh']:
        set_language(lang)
    
    # Pass the current language to the template
    return render_template('index.html', lang=current_language)

@app.route('/analysis')
def analysis_page():
    # Get language preference from query parameter or cookie
    lang = request.args.get('lang', request.cookies.get('language', 'en'))
    if lang in ['en', 'zh']:
        set_language(lang)
    
    # Pass the current language to the template
    return render_template('analysis.html', lang=current_language)

@app.route('/health')
def health_check():
    """Health check endpoint for Google Cloud Run"""
    return jsonify({
        'status': 'healthy', 
        'timestamp': datetime.datetime.now().isoformat(),
        'service': 'TradingAgents Crypto'
    })

@app.route('/api/set_language', methods=['POST'])
def change_language():
    """API endpoint to change the current language"""
    data = request.json
    print(f"[DEBUG] Language change request received: {data}")
    lang = data.get('lang', 'en')
    print(f"[DEBUG] Setting language to: {lang}")
    
    if lang in ['en', 'zh']:
        # 设置全局语言
        set_language(lang)
        print(f"[DEBUG] Language set to: {lang}, current_language is now: {current_language}")
        
        # 设置会话语言
        session['language'] = lang
        response = jsonify({'status': 'success', 'language': lang})
        response.set_cookie('language', lang, max_age=60*60*24*30)  # 30天过期
        print(f"[DEBUG] Session and cookie language set to: {lang}")
        return response
    else:
        print(f"[DEBUG] Unsupported language: {lang}")
        return jsonify({'status': 'error', 'message': 'Unsupported language'}), 400

@app.route('/api/get_translations', methods=['GET'])
def get_translations():
    """API endpoint to get translations for the current language"""
    from tradingagents.i18n.en import translations as en_translations
    from tradingagents.i18n.zh import translations as zh_translations
    
    section = request.args.get('section', 'interface')
    lang = request.args.get('lang', current_language)
    
    if lang not in ['en', 'zh']:
        lang = 'en'
    
    translations = {
        'en': en_translations,
        'zh': zh_translations
    }
    
    if section in translations[lang]:
        return jsonify(translations[lang][section])
    else:
        return jsonify({'error': 'Section not found'}), 404

@app.route('/api/start_analysis', methods=['POST'])
def start_analysis():
    data = request.json
    session_id = data.get('session_id', str(int(time.time())))
    
    # 打印语言设置信息
    print(f"[DEBUG] Analysis request received with language: {data.get('language', 'not set')}")
    print(f"[DEBUG] Current language from i18n module: {current_language}")
    
    # Store analysis configuration
    analysis_sessions[session_id] = {
        'config': data,
        'buffer': WebMessageBuffer(session_id),
        'status': 'running'
    }
    
    # Start analysis in background
    thread = threading.Thread(
        target=run_analysis_background, 
        args=(session_id, data)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'session_id': session_id, 'status': 'started'})

@app.route('/api/translate_reports', methods=['POST'])
def translate_reports():
    """API endpoint to translate all reports"""
    data = request.json
    session_id = data.get('session_id')
    
    if session_id not in analysis_sessions:
        return jsonify({'status': 'error', 'message': 'Session not found'}), 404
    
    buffer = analysis_sessions[session_id]['buffer']
    config = buffer.config
    
    # 翻译所有报告
    from tradingagents.i18n import translate_output, set_language
    set_language('zh')
    
    # 创建一个单独的线程来处理翻译，避免阻塞主线程
    def translate_in_background():
        try:
            translated_sections = {}
            for section_name, content in buffer.report_sections.items():
                if content:
                    try:
                        print(f"[DEBUG] Manually translating {section_name}")
                        translated_content = translate_output(content, config=config)
                        buffer.report_sections[section_name] = translated_content
                        translated_sections[section_name] = translated_content
                        # 发送更新到前端
                        socketio.emit('report_update', {
                            'section': section_name,
                            'content': translated_content
                        }, room=session_id)
                    except Exception as e:
                        print(f"[ERROR] Manual translation failed for {section_name}: {str(e)}")
                        import traceback
                        print(traceback.format_exc())
                        # 发送翻译失败通知
                        socketio.emit('translation_error', {
                            'section': section_name,
                            'error': str(e)
                        }, room=session_id)
            
            # 翻译完成后发送通知
            socketio.emit('translation_complete', {
                'status': 'success',
                'message': '翻译完成'
            }, room=session_id)
        except Exception as e:
            print(f"[ERROR] Translation thread failed: {str(e)}")
            import traceback
            print(traceback.format_exc())
            socketio.emit('translation_complete', {
                'status': 'error',
                'message': f'翻译过程出错: {str(e)}'
            }, room=session_id)
    
    # 启动翻译线程
    thread = threading.Thread(target=translate_in_background)
    thread.daemon = True
    thread.start()
    
    # 立即返回响应，不等待翻译完成
    return jsonify({
        'status': 'processing', 
        'message': '翻译处理中'
    })

def run_analysis_background(session_id: str, config: Dict):
    """Run the trading analysis in background thread"""
    import traceback
    try:
        if not is_production():
            print(f"[DEBUG] Starting analysis for session {session_id}")
            print(f"[DEBUG] Config: {safe_log_config(config)}")
            print(f"[DEBUG] Selected analysts: {config['analysts']}")
            print(f"[DEBUG] Language from config: {config.get('language', 'not set')}")
        
        buffer = analysis_sessions[session_id]['buffer']
        buffer.set_config(config)  # 设置配置
        buffer.add_message("System", f"Initializing analysis for {config['ticker']}...")
        # Update configuration based on user selections
        updated_config = DEFAULT_CONFIG.copy()
        updated_config.update({
            'llm_provider': config['llm_provider'],
            'backend_url': config['backend_url'],
            'api_key': config.get('api_key', ''),
            'shallow_thinker': config['shallow_thinker'],
            'deep_thinker': config['deep_thinker'],
            'research_depth': config['research_depth'],
            'session_id': session_id,  # Add session ID for unique memory collections
            'language': config.get('language', 'en')  # Add language preference
        })
        
        # Set language for i18n module
        from tradingagents.i18n import set_language
        set_language(updated_config['language'])
        
        # Initialize trading agents graph
        graph = TradingAgentsGraph(
            selected_analysts=config['analysts'],
            debug=False,
            config=updated_config
        )
        
        # Update analysis info
        buffer.add_message("System", f"Analyzing {config['ticker']} on {config['analysis_date']}...")
        socketio.emit('analysis_info_update', {
            'ticker': config['ticker'],
            'analysis_date': config['analysis_date']
        }, room=session_id)
        
        # Set initial progress
        progress_step = 10
        progress = progress_step
        buffer.update_progress(progress, "Initializing analysis...")
        
        # Set initial agent statuses
        for analyst in config['analysts']:
            if analyst == 'market':
                buffer.update_agent_status("Market Analyst", "in_progress")
            elif analyst == 'social':
                buffer.update_agent_status("Social Analyst", "pending")
            elif analyst == 'news':
                buffer.update_agent_status("News Analyst", "pending")
            elif analyst == 'fundamentals':
                buffer.update_agent_status("Fundamentals Analyst", "pending")
        
        buffer.update_agent_status("Bull Researcher", "pending")
        buffer.update_agent_status("Bear Researcher", "pending")
        buffer.update_agent_status("Research Manager", "pending")
        buffer.update_agent_status("Trader", "pending")
        buffer.update_agent_status("Portfolio Manager", "pending")
        
        # Run analysis
        buffer.update_progress(progress, "Running analysis...")
        
        try:
            # Stream results from the graph
            for chunk in graph.graph.stream(
                graph.propagator.create_initial_state(config['ticker'], config['analysis_date']),
                **graph.propagator.get_graph_args()
            ):
                # Update progress
                progress += progress_step
                if progress > 90:
                    progress = 90  # Cap at 90% until complete
                
                # Extract message content if available
                if "messages" in chunk and chunk["messages"] and len(chunk["messages"]) > 0:
                    content = chunk["messages"][-1].content
                    if len(content) > 500:  # Truncate very long messages
                        content = content[:500] + "..."
                    buffer.add_message("Analysis", content)
                
                # Update agent statuses based on chunk content
                if "market_report" in chunk and chunk["market_report"]:
                    buffer.update_report_section("market_report", chunk["market_report"])
                    buffer.update_agent_status("Market Analyst", "completed")
                    buffer.update_progress(progress, "Market analysis completed")
                    # 设置下一个分析师为in_progress
                    if "social" in config['analysts']:
                        buffer.update_agent_status("Social Analyst", "in_progress")
                
                if "sentiment_report" in chunk and chunk["sentiment_report"]:
                    buffer.update_report_section("sentiment_report", chunk["sentiment_report"])
                    buffer.update_agent_status("Social Analyst", "completed")
                    buffer.update_progress(progress, "Social sentiment analysis completed")
                    # 设置下一个分析师为in_progress
                    if "news" in config['analysts']:
                        buffer.update_agent_status("News Analyst", "in_progress")
                
                if "news_report" in chunk and chunk["news_report"]:
                    buffer.update_report_section("news_report", chunk["news_report"])
                    buffer.update_agent_status("News Analyst", "completed")
                    buffer.update_progress(progress, "News analysis completed")
                    # 设置下一个分析师为in_progress
                    if "fundamentals" in config['analysts']:
                        buffer.update_agent_status("Fundamentals Analyst", "in_progress")
                
                if "fundamentals_report" in chunk and chunk["fundamentals_report"]:
                    buffer.update_report_section("fundamentals_report", chunk["fundamentals_report"])
                    buffer.update_agent_status("Fundamentals Analyst", "completed")
                    buffer.update_progress(progress, "Fundamentals analysis completed")
                    # 设置Bull和Bear研究员为in_progress
                    buffer.update_agent_status("Bull Researcher", "in_progress")
                    buffer.update_agent_status("Bear Researcher", "in_progress")
                
                # Handle research team updates
                if "investment_debate_state" in chunk and chunk["investment_debate_state"]:
                    debate_state = chunk["investment_debate_state"]
                    
                    # Update Bull Researcher status and report
                    if "bull_history" in debate_state and debate_state["bull_history"]:
                        buffer.update_agent_status("Bull Researcher", "in_progress")
                        # Extract latest bull response
                        bull_responses = debate_state["bull_history"].split("\n")
                        latest_bull = bull_responses[-1] if bull_responses else ""
                        if latest_bull and len(latest_bull.strip()) > 0:
                            buffer.add_message("Bull Researcher", f"Bull Analysis: {latest_bull}")
                    
                    # Update Bear Researcher status and report  
                    if "bear_history" in debate_state and debate_state["bear_history"]:
                        buffer.update_agent_status("Bear Researcher", "in_progress")
                        # Extract latest bear response
                        bear_responses = debate_state["bear_history"].split("\n")
                        latest_bear = bear_responses[-1] if bear_responses else ""
                        if latest_bear and len(latest_bear.strip()) > 0:
                            buffer.add_message("Bear Researcher", f"Bear Analysis: {latest_bear}")
                    
                    # Update Research Manager status and final decision
                    if "judge_decision" in debate_state and debate_state["judge_decision"]:
                        buffer.update_report_section("investment_plan", debate_state["judge_decision"])
                        buffer.update_agent_status("Bull Researcher", "completed")
                        buffer.update_agent_status("Bear Researcher", "completed") 
                        buffer.update_agent_status("Research Manager", "completed")
                        buffer.add_message("Research Manager", f"Final Decision: {debate_state['judge_decision']}")
                        buffer.update_progress(progress, "Research team decision completed")
                        # 明确设置Trader为in_progress
                        buffer.update_agent_status("Trader", "in_progress")
                        
                        # 添加：Research Manager完成后立即触发翻译
                        if config.get('language') == 'zh':
                            print("[DEBUG] Research Manager completed, triggering immediate translation")
                            try:
                                from tradingagents.i18n import translate_output, set_language
                                set_language('zh')
                                
                                # 翻译已生成的报告
                                for section_name, content in buffer.report_sections.items():
                                    if content and section_name != "trader_investment_plan" and section_name != "final_trade_decision":
                                        try:
                                            print(f"[DEBUG] Immediate translation for {section_name} after Research Manager")
                                            translated_content = translate_output(content, config=config)
                                            buffer.report_sections[section_name] = translated_content
                                            socketio.emit('report_update', {
                                                'section': section_name,
                                                'content': translated_content
                                            }, room=session_id)
                                        except Exception as e:
                                            print(f"[ERROR] Immediate translation failed for {section_name}: {str(e)}")
                                            import traceback
                                            print(traceback.format_exc())
                            except Exception as e:
                                print(f"[ERROR] Failed to trigger immediate translation: {str(e)}")
                                import traceback
                                print(traceback.format_exc())
                
                # Handle trading team updates
                if "trader_investment_plan" in chunk and chunk["trader_investment_plan"]:
                    buffer.update_report_section("trader_investment_plan", chunk["trader_investment_plan"])
                    buffer.update_agent_status("Trader", "completed")
                    buffer.update_progress(progress, "Trading plan completed")
                    # 明确设置Portfolio Manager为in_progress
                    buffer.update_agent_status("Portfolio Manager", "in_progress")
                
                # Handle final decision
                if "final_trade_decision" in chunk and chunk["final_trade_decision"]:
                    buffer.update_report_section("final_trade_decision", chunk["final_trade_decision"])
                    buffer.update_agent_status("Portfolio Manager", "completed")
                    buffer.update_progress(100, "Analysis completed!")
            
            # 分析完成后，确保所有报告都已翻译
            if config.get('language') == 'zh':
                print("[DEBUG] Analysis completed, performing final translation check")
                from tradingagents.i18n import translate_output, set_language
                
                # 确保语言设置为中文
                set_language('zh')
                
                # 获取所有报告内容
                for section_name, content in buffer.report_sections.items():
                    if content:  # 只处理非空内容
                        try:
                            # 检查是否已经是中文
                            if not any('\u4e00' <= char <= '\u9fff' for char in content):
                                print(f"[DEBUG] Final translation for {section_name}")
                                translated_content = translate_output(content, config=config)
                                # 更新报告内容
                                buffer.report_sections[section_name] = translated_content
                                # 发送更新到前端
                                socketio.emit('report_update', {
                                    'section': section_name,
                                    'content': translated_content
                                }, room=session_id)
                        except Exception as e:
                            print(f"[ERROR] Final translation failed for {section_name}: {str(e)}")
                            print(traceback.format_exc())
            
            buffer.update_progress(100, "Analysis completed successfully!")
            analysis_sessions[session_id]['status'] = 'completed'
            
            # Clean up ChromaDB collections for this session after completion
            cleanup_session_collections(session_id)
            
        except Exception as e:
            error_msg = f"Analysis failed: {str(e)}"
            if not is_production():
                print(f"[ERROR] {error_msg}")
                print(safe_error_traceback(traceback.format_exc()))
            
            if session_id in analysis_sessions:
                analysis_sessions[session_id]['status'] = 'failed'
                analysis_sessions[session_id]['buffer'].add_message("Error", error_msg)
                analysis_sessions[session_id]['buffer'].update_progress(100, "Analysis failed")
    except Exception as e:
        print(f"[ERROR] Background analysis thread crashed: {str(e)}")
        print(traceback.format_exc())

@socketio.on('connect')
def handle_connect():
    emit('connected', {'status': 'Connected to TradingAgents'})

@socketio.on('join_session')
def handle_join_session(data):
    session_id = data['session_id']
    # Join the room for this session
    from flask_socketio import join_room
    join_room(session_id)
    
    # Send current state if session exists
    if session_id in analysis_sessions:
        buffer = analysis_sessions[session_id]['buffer']
        emit('session_state', {
            'messages': buffer.messages,
            'agent_status': buffer.agent_status,
            'report_sections': buffer.report_sections,
            'progress': buffer.progress,
            'current_step': buffer.current_step
        })

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    Path('templates').mkdir(exist_ok=True)
    Path('static').mkdir(exist_ok=True)
    
    # Use port from environment variable for Cloud Run compatibility
    port = int(os.environ.get('PORT', 8080))
    
    socketio.run(app, debug=False, host='0.0.0.0', port=port, allow_unsafe_werkzeug=True) 