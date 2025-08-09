# 双语实现计划 / Bilingual Implementation Plan

## 目标 / Objectives

- 实现完整的中英文双语界面 / Implement a complete Chinese-English bilingual interface
- 确保所有智能体的提示和报告都支持双语 / Ensure all agent prompts and reports support both languages
- 提供流畅的语言切换体验 / Provide a smooth language switching experience

## 实施步骤 / Implementation Steps

### 1. 扩展翻译文件 / Expand Translation Files

- [x] 创建基本的 i18n.py 模块 / Create basic i18n.py module
- [ ] 扩展界面翻译，确保覆盖所有UI元素 / Expand interface translations to cover all UI elements
- [ ] 为所有智能体提示添加翻译 / Add translations for all agent prompts

### 2. 修改智能体代码 / Modify Agent Code

- [x] 修改 research_manager.py 使用翻译的提示 / Modify research_manager.py to use translated prompts
- [ ] 修改其他所有智能体文件，使用 get_prompt 函数获取翻译后的提示：/ Modify all other agent files to use the get_prompt function:
  - [ ] market_analyst.py
  - [x] social_media_analyst.py (已修复报告生成问题 / Fixed report generation issue)
  - [ ] news_analyst.py
  - [ ] fundamentals_analyst.py
  - [ ] bull_researcher.py
  - [ ] bear_researcher.py
  - [ ] trader.py
  - [ ] risk_manager.py
  - [ ] aggresive_debator.py
  - [ ] conservative_debator.py
  - [ ] neutral_debator.py

### 3. 修改图构建代码 / Modify Graph Building Code

- [ ] 更新 TradingAgentsGraph 类，将语言设置传递给所有组件 / Update TradingAgentsGraph class to pass language setting to all components
- [ ] 确保在创建智能体时传递正确的语言参数 / Ensure correct language parameter is passed when creating agents

### 4. 改进前端界面 / Improve Frontend Interface

- [x] 添加语言切换按钮 / Add language switching buttons
- [x] 实现语言切换逻辑 / Implement language switching logic
- [x] 确保所有动态生成的内容使用正确的翻译 / Ensure all dynamically generated content uses correct translations

### 5. 报告生成和显示 / Report Generation and Display

- [ ] 修改报告生成逻辑，根据当前语言设置生成报告 / Modify report generation logic to generate reports based on current language setting
- [ ] 确保报告格式在两种语言下都正确显示 / Ensure report formatting displays correctly in both languages

### 6. 测试和验证 / Testing and Validation

- [ ] 测试所有界面元素在两种语言下的显示 / Test all interface elements in both languages
- [ ] 验证智能体讨论和报告在两种语言下的生成 / Validate agent discussions and reports generation in both languages
- [ ] 测试语言切换功能的稳定性 / Test stability of language switching functionality

## 优先级顺序 / Priority Order

1. 修复 Social Analyst 报告生成问题 / Fix Social Analyst report generation issue ✓
2. 完善智能体提示的翻译 / Complete translations for agent prompts
3. 实现报告的双语生成 / Implement bilingual report generation
4. 优化前端界面的语言切换体验 / Optimize language switching experience in frontend interface

## 注意事项 / Notes

- 确保翻译准确专业，特别是金融术语 / Ensure translations are accurate and professional, especially financial terminology
- 保持代码结构清晰，避免硬编码的字符串 / Maintain clear code structure and avoid hardcoded strings
- 考虑未来可能添加更多语言的可扩展性 / Consider extensibility for potentially adding more languages in the future 