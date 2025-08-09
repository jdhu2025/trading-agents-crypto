# 从原始i18n.py文件迁移
from .en import translations as en_translations
from .zh import translations as zh_translations
import os

# 导出current_language供其他模块使用
__all__ = ['current_language', 'set_language', 'get_text', 'get_prompt', 'translate_output']

# 默认语言
current_language = "en"

def set_language(lang):
    """Set the current language"""
    global current_language
    print(f"[DEBUG] i18n.set_language called with: {lang}, current value: {current_language}")
    if lang in ["en", "zh"]:
        current_language = lang
        print(f"[DEBUG] i18n.current_language now set to: {current_language}")
    else:
        print(f"[WARNING] Unsupported language: {lang}, keeping current_language as: {current_language}")
        raise ValueError(f"Unsupported language: {lang}")

def get_text(section, key):
    """Get translated text for a key"""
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
    """Get translated prompt with variable substitution"""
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

def translate_output(text, target_lang=None, config=None):
    """
    翻译输出内容到目标语言
    如果未指定目标语言，则使用当前设置的语言
    """
    global current_language
    
    if target_lang is None:
        target_lang = current_language
    
    print(f"[DEBUG] translate_output called with target_lang={target_lang}, current_language={current_language}")
    
    # 如果已经是英文且目标是英文，或者内容为空，直接返回
    if target_lang == "en" or not text:
        print(f"[DEBUG] No translation needed: target_lang={target_lang} or empty text")
        return text
    
    # 强制设置为中文，以防current_language值不正确
    target_lang = "zh"
    
    # 检查文本是否已经是中文
    if any('\u4e00' <= char <= '\u9fff' for char in text):
        print(f"[DEBUG] Text appears to be already in Chinese, skipping translation")
        return text
    
    print(f"[DEBUG] Starting translation from English to Chinese, text length: {len(text)}")
    
    # 如果文本过长，分段翻译
    MAX_CHUNK_SIZE = 2000  # 每次翻译的最大字符数
    if len(text) > MAX_CHUNK_SIZE:
        print(f"[DEBUG] Text is too long ({len(text)} chars), splitting into chunks")
        chunks = []
        current_chunk = ""
        
        # 按段落分割文本
        paragraphs = text.split('\n\n')
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) + 2 <= MAX_CHUNK_SIZE:
                if current_chunk:
                    current_chunk += '\n\n'
                current_chunk += paragraph
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = paragraph
        
        if current_chunk:
            chunks.append(current_chunk)
        
        print(f"[DEBUG] Split text into {len(chunks)} chunks")
        
        # 逐段翻译
        translated_chunks = []
        for i, chunk in enumerate(chunks):
            print(f"[DEBUG] Translating chunk {i+1}/{len(chunks)}, length: {len(chunk)}")
            try:
                # 添加重试机制
                max_retries = 3
                retry_count = 0
                translated_chunk = None
                
                while retry_count < max_retries:
                    try:
                        translated_chunk = _translate_text(chunk, target_lang, config)
                        break  # 翻译成功，退出循环
                    except Exception as e:
                        retry_count += 1
                        print(f"[WARNING] Translation attempt {retry_count} failed: {str(e)}")
                        if retry_count >= max_retries:
                            raise  # 重试次数用完，抛出异常
                        time.sleep(1)  # 等待1秒后重试
                
                if translated_chunk:
                    translated_chunks.append(translated_chunk)
                    print(f"[DEBUG] Successfully translated chunk {i+1}/{len(chunks)}")
                else:
                    # 如果所有重试都失败，保留原文
                    translated_chunks.append(chunk)
                    print(f"[WARNING] All translation attempts failed for chunk {i+1}, keeping original")
            except Exception as e:
                print(f"[ERROR] Failed to translate chunk {i+1}: {str(e)}")
                import traceback
                print(traceback.format_exc())
                # 如果翻译失败，保留原文
                translated_chunks.append(chunk)
        
        # 合并翻译结果
        result = '\n\n'.join(translated_chunks)
        print(f"[DEBUG] Translation completed, original length: {len(text)}, translated length: {len(result)}")
        return result
    
    # 对于较短的文本，直接翻译
    try:
        # 添加重试机制
        max_retries = 3
        retry_count = 0
        result = None
        
        while retry_count < max_retries:
            try:
                result = _translate_text(text, target_lang, config)
                break  # 翻译成功，退出循环
            except Exception as e:
                retry_count += 1
                print(f"[WARNING] Translation attempt {retry_count} failed: {str(e)}")
                if retry_count >= max_retries:
                    raise  # 重试次数用完，抛出异常
                time.sleep(1)  # 等待1秒后重试
        
        if result:
            print(f"[DEBUG] Translation completed, original length: {len(text)}, translated length: {len(result)}")
            return result
        else:
            print(f"[WARNING] All translation attempts failed, keeping original")
            return text
    except Exception as e:
        print(f"[ERROR] Translation failed: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return text  # 如果翻译失败，返回原文

def _translate_text(text, target_lang, config):
    """内部函数，实际执行翻译操作"""
    import time
    start_time = time.time()
    
    # 导入需要的库
    try:
        from langchain_openai import ChatOpenAI
        import json
        
        print(f"[DEBUG] Starting translation process")
        
        # 获取API密钥 - 优先使用环境变量，其次使用配置文件
        api_key = os.environ.get("OPENAI_API_KEY")
        
        # 如果环境变量中没有API密钥，尝试从配置中获取
        if not api_key and config:
            api_key = config.get("api_key")
            print(f"[DEBUG] Using API key from config")
            
        # 如果没有找到API密钥，尝试从默认配置获取
        if not api_key:
            try:
                from tradingagents.config.default import DEFAULT_CONFIG
                api_key = DEFAULT_CONFIG.get("api_key")
                print(f"[DEBUG] Using API key from DEFAULT_CONFIG")
            except ImportError:
                print(f"[ERROR] Could not import DEFAULT_CONFIG")
                pass
                
        if not api_key:
            print("[WARNING] No OpenAI API key found for translation, returning original text")
            return text
            
        # 获取API URL
        base_url = None
        if config and "backend_url" in config:
            base_url = config.get("backend_url")
            print(f"[DEBUG] Using custom API URL for translation: {base_url}")
        else:
            print(f"[WARNING] No backend_url found in config")
            
        # 创建翻译模型
        try:
            print(f"[DEBUG] Creating translation model with api_key={api_key[:5]}...{api_key[-4:] if len(api_key) > 5 else ''} and base_url={base_url}")
            model = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.1,
                api_key=api_key,
                base_url=base_url,  # 使用配置中的API URL
                request_timeout=60  # 设置60秒超时
            )
        except Exception as e:
            print(f"[ERROR] Failed to create ChatOpenAI model: {str(e)}")
            import traceback
            print(traceback.format_exc())
            raise
        
        # 翻译提示
        messages = [
            {"role": "system", "content": "你是一个专业的翻译助手。请将以下英文内容翻译成流畅、准确的中文，保持原文的专业性和技术术语的准确性。这是关于加密货币交易分析的内容。"},
            {"role": "user", "content": f"请翻译以下内容到中文:\n\n{text}"}
        ]
        
        # 获取翻译结果
        print(f"[DEBUG] Sending translation request, text length: {len(text)}")
        try:
            result = model.invoke(messages)
            translated_text = result.content
            
            # 检查翻译结果是否为空
            if not translated_text or len(translated_text.strip()) == 0:
                print(f"[WARNING] Received empty translation result, returning original text")
                return text
                
            # 检查翻译结果是否包含中文字符
            if not any('\u4e00' <= char <= '\u9fff' for char in translated_text):
                print(f"[WARNING] Translation result doesn't contain Chinese characters, might be an error")
                
            end_time = time.time()
            print(f"[INFO] Successfully translated content to {target_lang} in {end_time - start_time:.2f} seconds")
            return translated_text
        except Exception as e:
            print(f"[ERROR] Translation API call failed: {str(e)}")
            import traceback
            print(traceback.format_exc())
            raise
    except Exception as e:
        print(f"[ERROR] Translation failed: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return text  # 出错时返回原文
