"""
代码模板生成器模块
"""
import os
import json
from typing import Dict, List, Any, Optional
from jinja2 import Template, Environment, BaseLoader
from dataclasses import dataclass
from .diff_analyzer import ChangePattern, CodeChange

@dataclass
class ModificationTemplate:
    """修改模板数据类"""
    name: str
    description: str
    steps: List[str]
    code_templates: Dict[str, str]
    file_patterns: List[str]
    variables: Dict[str, Any]
    examples: List[str]

class TemplateGenerator:
    """代码模板生成器"""
    
    def __init__(self):
        self.jinja_env = Environment(loader=BaseLoader())
        self.template_cache = {}
    
    def generate_modification_template(
        self, 
        patterns: List[ChangePattern], 
        openai_analysis: Dict[str, Any],
        keywords: List[str]
    ) -> ModificationTemplate:
        """
        生成修改模板
        
        Args:
            patterns: 变更模式列表
            openai_analysis: OpenAI分析结果
            keywords: 关键词
            
        Returns:
            修改模板
        """
        # 分析文件类型和扩展名
        file_types = self._analyze_file_types(patterns)
        
        # 生成步骤
        steps = self._generate_steps(patterns, openai_analysis)
        
        # 生成代码模板
        code_templates = self._generate_code_templates(patterns, file_types, openai_analysis)
        
        # 生成文件模式
        file_patterns = self._generate_file_patterns(patterns)
        
        # 提取变量
        variables = self._extract_variables(patterns, keywords)
        
        # 生成示例
        examples = self._generate_examples(patterns)
        
        return ModificationTemplate(
            name=f"{'_'.join(keywords)}_modification_template",
            description=f"基于关键词 {', '.join(keywords)} 的代码修改模板",
            steps=steps,
            code_templates=code_templates,
            file_patterns=file_patterns,
            variables=variables,
            examples=examples
        )
    
    def _analyze_file_types(self, patterns: List[ChangePattern]) -> Dict[str, int]:
        """分析文件类型"""
        file_types = {}
        
        for pattern in patterns:
            for file_path in pattern.files_affected:
                ext = os.path.splitext(file_path)[1].lower()
                if ext:
                    file_types[ext] = file_types.get(ext, 0) + 1
                    
        return file_types
    
    def _generate_steps(self, patterns: List[ChangePattern], openai_analysis: Dict[str, Any]) -> List[str]:
        """生成修改步骤"""
        steps = []
        
        # 从OpenAI分析结果中获取步骤
        if 'steps' in openai_analysis:
            steps.extend(openai_analysis['steps'])
        else:
            # 默认步骤
            steps = [
                "1. 备份现有代码",
                "2. 分析目标文件",
                "3. 应用修改模式",
                "4. 更新相关依赖",
                "5. 运行测试验证",
                "6. 提交代码变更"
            ]
        
        # 根据模式添加特定步骤
        if any(p.pattern_type == 'import_changes' for p in patterns):
            steps.insert(-2, "- 更新导入语句")
            
        if any(p.pattern_type == 'config_changes' for p in patterns):
            steps.insert(-2, "- 更新配置文件")
            
        if any(p.pattern_type == 'test_changes' for p in patterns):
            steps.append("- 更新相关测试用例")
        
        return steps
    
    def _generate_code_templates(
        self, 
        patterns: List[ChangePattern], 
        file_types: Dict[str, int],
        openai_analysis: Dict[str, Any]
    ) -> Dict[str, str]:
        """生成代码模板"""
        templates = {}
        
        # 从OpenAI分析结果获取模板
        if 'code_templates' in openai_analysis:
            templates.update(openai_analysis['code_templates'])
        
        # 为主要文件类型生成模板
        for ext, count in file_types.items():
            if count >= 2:  # 只为频繁修改的文件类型生成模板
                template = self._create_file_template(ext, patterns)
                if template:
                    templates[ext] = template
        
        # 生成通用模板
        if not templates:
            templates['general'] = self._create_general_template(patterns)
        
        return templates
    
    def _create_file_template(self, file_ext: str, patterns: List[ChangePattern]) -> Optional[str]:
        """为特定文件类型创建模板"""
        template_map = {
            '.py': self._create_python_template,
            '.js': self._create_javascript_template,
            '.ts': self._create_typescript_template,
            '.java': self._create_java_template,
            '.cpp': self._create_cpp_template,
            '.c': self._create_c_template,
            '.json': self._create_json_template,
            '.yml': self._create_yaml_template,
            '.yaml': self._create_yaml_template,
        }
        
        creator = template_map.get(file_ext)
        if creator:
            return creator(patterns)
        
        return None
    
    def _create_python_template(self, patterns: List[ChangePattern]) -> str:
        """创建Python模板"""
        has_imports = any(p.pattern_type == 'import_changes' for p in patterns)
        has_functions = any(p.pattern_type == 'function_signature_changes' for p in patterns)
        
        template = ""
        
        if has_imports:
            template += """# 导入语句修改
{% for import_stmt in imports %}
{{ import_stmt }}
{% endfor %}

"""
        
        if has_functions:
            template += """# 函数修改
def {{ function_name }}({{ parameters }}):
    \"\"\"
    {{ function_description }}
    
    Args:
        {{ args_description }}
    
    Returns:
        {{ return_description }}
    \"\"\"
    # TODO: 实现函数逻辑
    {{ function_body }}

"""
        
        template += """# 通用Python代码模板
class {{ class_name }}:
    \"\"\"{{ class_description }}\"\"\"
    
    def __init__(self, {{ init_parameters }}):
        {{ init_body }}
    
    def {{ method_name }}(self, {{ method_parameters }}):
        \"\"\"{{ method_description }}\"\"\"
        {{ method_body }}
"""
        
        return template
    
    def _create_javascript_template(self, patterns: List[ChangePattern]) -> str:
        """创建JavaScript模板"""
        return """// JavaScript代码模板
{% if imports %}
// 导入语句
{% for import_stmt in imports %}
{{ import_stmt }}
{% endfor %}
{% endif %}

// 函数定义
function {{ function_name }}({{ parameters }}) {
    // TODO: 实现函数逻辑
    {{ function_body }}
}

// 类定义
class {{ class_name }} {
    constructor({{ constructor_parameters }}) {
        {{ constructor_body }}
    }
    
    {{ method_name }}({{ method_parameters }}) {
        {{ method_body }}
    }
}

// 导出
export { {{ exports }} };
"""
    
    def _create_typescript_template(self, patterns: List[ChangePattern]) -> str:
        """创建TypeScript模板"""
        return """// TypeScript代码模板
{% if imports %}
// 导入语句
{% for import_stmt in imports %}
{{ import_stmt }}
{% endfor %}
{% endif %}

// 接口定义
interface {{ interface_name }} {
    {{ interface_properties }}
}

// 类型定义
type {{ type_name }} = {{ type_definition }};

// 函数定义
function {{ function_name }}({{ parameters }}: {{ parameter_types }}): {{ return_type }} {
    // TODO: 实现函数逻辑
    {{ function_body }}
}

// 类定义
class {{ class_name }} implements {{ interface_name }} {
    private {{ private_properties }}: {{ property_types }};
    
    constructor({{ constructor_parameters }}: {{ constructor_types }}) {
        {{ constructor_body }}
    }
    
    public {{ method_name }}({{ method_parameters }}: {{ method_types }}): {{ method_return_type }} {
        {{ method_body }}
    }
}
"""
    
    def _create_java_template(self, patterns: List[ChangePattern]) -> str:
        """创建Java模板"""
        return """// Java代码模板
package {{ package_name }};

{% if imports %}
// 导入语句
{% for import_stmt in imports %}
{{ import_stmt }}
{% endfor %}
{% endif %}

/**
 * {{ class_description }}
 */
public class {{ class_name }} {{ extends_clause }} {{ implements_clause }} {
    
    // 字段定义
    private {{ field_type }} {{ field_name }};
    
    /**
     * 构造函数
     */
    public {{ class_name }}({{ constructor_parameters }}) {
        {{ constructor_body }}
    }
    
    /**
     * {{ method_description }}
     */
    public {{ return_type }} {{ method_name }}({{ method_parameters }}) {
        // TODO: 实现方法逻辑
        {{ method_body }}
    }
}
"""
    
    def _create_cpp_template(self, patterns: List[ChangePattern]) -> str:
        """创建C++模板"""
        return """// C++代码模板
#pragma once

{% if includes %}
// 包含文件
{% for include in includes %}
{{ include }}
{% endfor %}
{% endif %}

/**
 * {{ class_description }}
 */
class {{ class_name }} {
private:
    {{ private_members }}

public:
    // 构造函数
    {{ class_name }}({{ constructor_parameters }});
    
    // 析构函数
    virtual ~{{ class_name }}();
    
    // 成员函数
    {{ return_type }} {{ method_name }}({{ method_parameters }});
};
"""
    
    def _create_c_template(self, patterns: List[ChangePattern]) -> str:
        """创建C模板"""
        return """// C代码模板
#include <stdio.h>
#include <stdlib.h>
{% if includes %}
{% for include in includes %}
{{ include }}
{% endfor %}
{% endif %}

// 结构体定义
typedef struct {{ struct_name }} {
    {{ struct_members }}
} {{ struct_name }}_t;

// 函数声明
{{ return_type }} {{ function_name }}({{ parameters }});

// 函数实现
{{ return_type }} {{ function_name }}({{ parameters }}) {
    // TODO: 实现函数逻辑
    {{ function_body }}
}
"""
    
    def _create_json_template(self, patterns: List[ChangePattern]) -> str:
        """创建JSON模板"""
        return """{
  "{{ key1 }}": "{{ value1 }}",
  "{{ key2 }}": {
    "{{ nested_key }}": "{{ nested_value }}",
    "{{ array_key }}": [
      "{{ array_item1 }}",
      "{{ array_item2 }}"
    ]
  },
  "{{ key3 }}": {{ numeric_value }}
}"""
    
    def _create_yaml_template(self, patterns: List[ChangePattern]) -> str:
        """创建YAML模板"""
        return """# YAML配置模板
{{ key1 }}: {{ value1 }}

{{ section1 }}:
  {{ nested_key1 }}: {{ nested_value1 }}
  {{ nested_key2 }}: {{ nested_value2 }}
  
{{ section2 }}:
  - {{ list_item1 }}
  - {{ list_item2 }}
  - name: {{ item_name }}
    value: {{ item_value }}
"""
    
    def _create_general_template(self, patterns: List[ChangePattern]) -> str:
        """创建通用模板"""
        return """# 通用代码修改模板

## 修改说明
根据分析的提交记录，识别出以下修改模式：

{% for pattern in patterns %}
- {{ pattern.description }}（频率: {{ pattern.frequency }}）
{% endfor %}

## 代码结构
```
{{ project_structure }}
```

## 修改示例
```{{ language }}
// 原代码
{{ old_code }}

// 修改后代码
{{ new_code }}
```

## 注意事项
- {{ note1 }}
- {{ note2 }}
- {{ note3 }}
"""
    
    def _generate_file_patterns(self, patterns: List[ChangePattern]) -> List[str]:
        """生成文件模式"""
        file_patterns = set()
        
        for pattern in patterns:
            for file_path in pattern.files_affected:
                # 提取文件模式
                if '/' in file_path:
                    dir_pattern = '/'.join(file_path.split('/')[:-1]) + '/*'
                    file_patterns.add(dir_pattern)
                
                # 提取扩展名模式
                ext = os.path.splitext(file_path)[1]
                if ext:
                    file_patterns.add(f'*{ext}')
        
        return list(file_patterns)
    
    def _extract_variables(self, patterns: List[ChangePattern], keywords: List[str]) -> Dict[str, Any]:
        """提取模板变量"""
        variables = {
            'keywords': keywords,
            'timestamp': '{{ timestamp }}',
            'author': '{{ author }}',
            'project_name': '{{ project_name }}',
        }
        
        # 从模式中提取常见变量
        for pattern in patterns:
            if pattern.examples:
                example = pattern.examples[0]
                if example.function_name:
                    variables['function_name'] = example.function_name
                if example.class_name:
                    variables['class_name'] = example.class_name
        
        return variables
    
    def _generate_examples(self, patterns: List[ChangePattern]) -> List[str]:
        """生成示例"""
        examples = []
        
        for pattern in patterns:
            if pattern.examples:
                example = pattern.examples[0]
                example_text = f"""
文件: {example.file_path}
类型: {example.change_type}
"""
                if example.old_code:
                    example_text += f"原代码: {example.old_code[:100]}...\n"
                if example.new_code:
                    example_text += f"新代码: {example.new_code[:100]}...\n"
                
                examples.append(example_text)
        
        return examples
    
    def render_template(self, template: ModificationTemplate, variables: Dict[str, Any]) -> str:
        """
        渲染模板
        
        Args:
            template: 修改模板
            variables: 模板变量
            
        Returns:
            渲染后的文本
        """
        try:
            # 合并变量
            all_variables = {**template.variables, **variables}
            
            # 选择主要的代码模板
            main_template = None
            if template.code_templates:
                # 优先选择.py或general模板
                for key in ['.py', 'general', list(template.code_templates.keys())[0]]:
                    if key in template.code_templates:
                        main_template = template.code_templates[key]
                        break
            
            if main_template:
                jinja_template = self.jinja_env.from_string(main_template)
                return jinja_template.render(**all_variables)
            else:
                return f"# {template.name}\n\n{template.description}\n\n步骤:\n" + \
                       "\n".join(f"- {step}" for step in template.steps)
                       
        except Exception as e:
            return f"模板渲染错误: {e}"
    
    def export_template(self, template: ModificationTemplate, output_path: str) -> bool:
        """
        导出模板到文件
        
        Args:
            template: 修改模板
            output_path: 输出路径
            
        Returns:
            是否成功
        """
        try:
            template_data = {
                'name': template.name,
                'description': template.description,
                'steps': template.steps,
                'code_templates': template.code_templates,
                'file_patterns': template.file_patterns,
                'variables': template.variables,
                'examples': template.examples
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(template_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"导出模板失败: {e}")
            return False
