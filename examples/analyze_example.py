#!/usr/bin/env python3
"""
Git Commit Analyzer 使用示例脚本
"""
import os
import sys

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import GitCommitAnalyzer
from rich.console import Console

console = Console()

def example_basic_analysis():
    """基本分析示例"""
    console.print("🔍 运行基本分析示例...", style="blue")
    
    # 创建分析器
    analyzer = GitCommitAnalyzer()
    
    # 示例参数（请修改为实际的仓库路径）
    repo_path = "."  # 当前目录
    keywords = ["fix", "bug"]
    
    try:
        # 执行分析
        results = analyzer.analyze_repository(
            repo_path=repo_path,
            keywords=keywords,
            max_commits=10,
            use_ai=False  # 示例中禁用AI功能
        )
        
        console.print("✅ 分析完成!", style="green")
        console.print(f"找到 {results['total_commits']} 个相关提交")
        console.print(f"识别出 {len(results['analysis']['patterns'])} 种变更模式")
        
    except Exception as e:
        console.print(f"❌ 分析失败: {e}", style="red")

def example_ai_analysis():
    """AI增强分析示例"""
    console.print("🤖 运行AI增强分析示例...", style="blue")
    
    # 检查是否配置了OpenAI API
    if not os.getenv('OPENAI_API_KEY'):
        console.print("⚠️ 未配置OPENAI_API_KEY，跳过AI分析示例", style="yellow")
        return
    
    analyzer = GitCommitAnalyzer()
    
    repo_path = "."
    keywords = ["performance", "optimize"]
    
    try:
        results = analyzer.analyze_repository(
            repo_path=repo_path,
            keywords=keywords,
            max_commits=5,
            use_ai=True
        )
        
        console.print("✅ AI分析完成!", style="green")
        
        if 'ai_analysis' in results and 'summary' in results['ai_analysis']:
            console.print("📊 AI分析总结:")
            console.print(results['ai_analysis']['summary'])
        
    except Exception as e:
        console.print(f"❌ AI分析失败: {e}", style="red")

def example_template_generation():
    """模板生成示例"""
    console.print("📝 运行模板生成示例...", style="blue")
    
    analyzer = GitCommitAnalyzer()
    
    repo_path = "."
    keywords = ["refactor"]
    
    try:
        results = analyzer.analyze_repository(
            repo_path=repo_path,
            keywords=keywords,
            max_commits=3,
            use_ai=False
        )
        
        template = results['template']
        
        console.print("✅ 模板生成完成!", style="green")
        console.print(f"模板名称: {template['name']}")
        console.print(f"修改步骤数: {len(template['steps'])}")
        console.print(f"代码模板数: {len(template['code_templates'])}")
        
        # 保存模板示例
        output_file = "example_template.json"
        analyzer.template_generator.export_template(
            analyzer.template_generator.generate_modification_template(
                results['analysis']['patterns'],
                {},
                keywords
            ),
            output_file
        )
        console.print(f"📁 模板已保存到: {output_file}")
        
    except Exception as e:
        console.print(f"❌ 模板生成失败: {e}", style="red")

def main():
    """主函数"""
    console.print("🚀 Git Commit Analyzer 示例程序", style="bold blue")
    console.print()
    
    # 运行示例
    example_basic_analysis()
    console.print()
    
    example_ai_analysis()
    console.print()
    
    example_template_generation()
    console.print()
    
    console.print("✨ 所有示例运行完成!", style="green")

if __name__ == "__main__":
    main()
