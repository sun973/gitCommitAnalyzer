"""
OpenAI API 集成模块，用于代码模式分析
"""
import json
from typing import List, Dict, Optional, Any
from openai import OpenAI
from .config import config
from .diff_analyzer import ChangePattern, CodeChange

class OpenAIAnalyzer:
    """OpenAI分析器"""
    
    def __init__(self):
        """初始化OpenAI客户端"""
        if not config.validate():
            raise ValueError("OpenAI配置无效")
            
        self.client = OpenAI(
            api_key=config.openai_api_key,
            base_url=config.openai_base_url
        )
        self.model = config.openai_model
    
    def analyze_code_patterns(self, patterns: List[ChangePattern], keywords: List[str]) -> Dict[str, Any]:
        """
        分析代码变更模式
        
        Args:
            patterns: 变更模式列表
            keywords: 搜索关键词
            
        Returns:
            分析结果
        """
        try:
            prompt = self._create_pattern_analysis_prompt(patterns, keywords)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的代码分析专家，擅长识别代码变更模式并生成通用的修改方案。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            result = response.choices[0].message.content
            return self._parse_pattern_analysis_result(result)
            
        except Exception as e:
            print(f"OpenAI分析失败: {e}")
            return {"error": str(e)}
    
    def generate_modification_template(self, analysis_result: Dict[str, Any], keywords: List[str]) -> Dict[str, Any]:
        """
        生成代码修改模板
        
        Args:
            analysis_result: 模式分析结果
            keywords: 关键词
            
        Returns:
            修改模板
        """
        try:
            prompt = self._create_template_generation_prompt(analysis_result, keywords)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个代码模板生成专家，能够根据分析结果生成通用的代码修改模板和步骤指南。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=3000
            )
            
            result = response.choices[0].message.content
            return self._parse_template_result(result)
            
        except Exception as e:
            print(f"模板生成失败: {e}")
            return {"error": str(e)}
    
    def summarize_changes(self, changes: List[CodeChange], keywords: List[str]) -> str:
        """
        总结代码变更
        
        Args:
            changes: 代码变更列表
            keywords: 关键词
            
        Returns:
            变更总结
        """
        try:
            prompt = self._create_summary_prompt(changes, keywords)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个代码变更总结专家，能够简洁地总结代码变更的要点。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=800
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"变更总结失败: {e}")
            return f"总结失败: {e}"
    
    def _create_pattern_analysis_prompt(self, patterns: List[ChangePattern], keywords: List[str]) -> str:
        """创建模式分析提示"""
        patterns_text = ""
        for i, pattern in enumerate(patterns, 1):
            patterns_text += f"\n{i}. 模式类型: {pattern.pattern_type}\n"
            patterns_text += f"   频率: {pattern.frequency}\n"
            patterns_text += f"   描述: {pattern.description}\n"
            patterns_text += f"   影响文件: {', '.join(list(pattern.files_affected)[:5])}\n"
            
            if pattern.examples:
                patterns_text += "   示例变更:\n"
                for j, example in enumerate(pattern.examples[:2], 1):
                    patterns_text += f"     {j}) 文件: {example.file_path}\n"
                    patterns_text += f"        类型: {example.change_type}\n"
                    if example.old_code:
                        patterns_text += f"        原代码: {example.old_code[:100]}...\n"
                    if example.new_code:
                        patterns_text += f"        新代码: {example.new_code[:100]}...\n"
        
        return f"""
请分析以下代码变更模式，并识别其中的共同特征和修改规律：

关键词: {', '.join(keywords)}

识别到的变更模式:
{patterns_text}

请提供以下分析：
1. 主要变更类型和目的
2. 共同的代码修改模式
3. 可能的代码规范或最佳实践
4. 建议的通用修改策略

请以JSON格式返回分析结果，包含以下字段：
- main_purpose: 主要目的
- common_patterns: 共同模式列表
- best_practices: 最佳实践建议
- modification_strategy: 修改策略
"""
    
    def _create_template_generation_prompt(self, analysis_result: Dict[str, Any], keywords: List[str]) -> str:
        """创建模板生成提示"""
        analysis_text = json.dumps(analysis_result, ensure_ascii=False, indent=2)
        
        return f"""
基于以下代码模式分析结果，生成一个通用的代码修改模板：

关键词: {', '.join(keywords)}

分析结果:
{analysis_text}

请生成以下内容：
1. 修改步骤清单
2. 代码模板示例
3. 注意事项
4. 测试建议

请以JSON格式返回，包含以下字段：
- steps: 修改步骤列表
- code_templates: 代码模板字典 (文件类型 -> 模板)
- notes: 注意事项列表
- testing_suggestions: 测试建议列表
"""
    
    def _create_summary_prompt(self, changes: List[CodeChange], keywords: List[str]) -> str:
        """创建总结提示"""
        changes_text = ""
        for i, change in enumerate(changes[:10], 1):  # 限制显示前10个变更
            changes_text += f"\n{i}. 文件: {change.file_path}\n"
            changes_text += f"   类型: {change.change_type}\n"
            if change.function_name:
                changes_text += f"   函数: {change.function_name}\n"
            if change.old_code:
                changes_text += f"   原代码: {change.old_code[:50]}...\n"
            if change.new_code:
                changes_text += f"   新代码: {change.new_code[:50]}...\n"
        
        return f"""
请总结以下代码变更，关键词为: {', '.join(keywords)}

代码变更详情:
{changes_text}

请提供简洁的总结，包括：
1. 主要变更内容
2. 变更目的
3. 影响范围
"""
    
    def _parse_pattern_analysis_result(self, result: str) -> Dict[str, Any]:
        """解析模式分析结果"""
        try:
            # 尝试解析JSON
            if result.strip().startswith('{'):
                return json.loads(result)
            else:
                # 如果不是JSON格式，解析文本
                return {
                    "main_purpose": "代码优化和功能改进",
                    "common_patterns": ["基于关键词的代码修改"],
                    "best_practices": ["遵循现有代码风格"],
                    "modification_strategy": "渐进式修改",
                    "raw_analysis": result
                }
        except json.JSONDecodeError:
            return {
                "main_purpose": "代码分析",
                "common_patterns": [],
                "best_practices": [],
                "modification_strategy": "基于分析结果修改",
                "raw_analysis": result
            }
    
    def _parse_template_result(self, result: str) -> Dict[str, Any]:
        """解析模板生成结果"""
        try:
            # 尝试解析JSON
            if result.strip().startswith('{'):
                return json.loads(result)
            else:
                # 如果不是JSON格式，解析文本
                return {
                    "steps": ["1. 分析现有代码", "2. 应用修改模式", "3. 测试验证"],
                    "code_templates": {"general": "// 通用代码模板\n// TODO: 根据具体需求修改"},
                    "notes": ["遵循现有代码规范", "注意向后兼容性"],
                    "testing_suggestions": ["单元测试", "集成测试"],
                    "raw_template": result
                }
        except json.JSONDecodeError:
            return {
                "steps": [],
                "code_templates": {},
                "notes": [],
                "testing_suggestions": [],
                "raw_template": result
            }
