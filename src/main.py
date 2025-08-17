"""
Git Commit Analyzer 主程序
命令行界面实现
"""
import os
import sys
import json
from typing import List, Dict, Any
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax

from .config import config
from .git_analyzer import GitAnalyzer, CommitInfo
from .diff_analyzer import DiffAnalyzer
from .openai_analyzer import OpenAIAnalyzer
from .template_generator import TemplateGenerator

console = Console()

class GitCommitAnalyzer:
    """Git提交分析器主类"""
    
    def __init__(self):
        self.git_analyzer = None
        self.diff_analyzer = DiffAnalyzer()
        self.openai_analyzer = None
        self.template_generator = TemplateGenerator()
    
    def analyze_repository(
        self, 
        repo_path: str, 
        keywords: List[str], 
        max_commits: int = 50,
        use_ai: bool = True,
        output_file: str = None
    ) -> Dict[str, Any]:
        """
        分析仓库
        
        Args:
            repo_path: 仓库路径
            keywords: 关键词列表
            max_commits: 最大提交数量
            use_ai: 是否使用AI分析
            output_file: 输出文件路径
            
        Returns:
            分析结果
        """
        results = {}
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # 初始化Git分析器
            task1 = progress.add_task("正在初始化Git分析器...", total=None)
            try:
                self.git_analyzer = GitAnalyzer(repo_path)
                progress.update(task1, description="✅ Git分析器初始化完成")
            except Exception as e:
                progress.update(task1, description=f"❌ Git分析器初始化失败: {e}")
                return {"error": f"Git分析器初始化失败: {e}"}
            
            # 搜索提交记录
            task2 = progress.add_task("正在搜索提交记录...", total=None)
            commits = self.git_analyzer.search_commits(keywords, max_commits)
            progress.update(task2, description=f"✅ 找到 {len(commits)} 个相关提交")
            
            if not commits:
                progress.update(task2, description="❌ 未找到相关提交记录")
                return {"error": "未找到相关提交记录"}
            
            # 分析代码差异
            task3 = progress.add_task("正在分析代码差异...", total=None)
            file_diffs = {}
            for i, commit in enumerate(commits):
                diffs = self.git_analyzer.get_commit_diff(commit.hash)
                file_diffs[commit.hash] = diffs
                progress.update(task3, description=f"正在分析差异... ({i+1}/{len(commits)})")
            
            progress.update(task3, description="✅ 代码差异分析完成")
            
            # 分析变更模式
            task4 = progress.add_task("正在识别变更模式...", total=None)
            analysis_result = self.diff_analyzer.analyze_commits(commits, file_diffs)
            progress.update(task4, description="✅ 变更模式识别完成")
            
            # AI分析（可选）
            ai_analysis = {}
            if use_ai:
                try:
                    task5 = progress.add_task("正在进行AI分析...", total=None)
                    self.openai_analyzer = OpenAIAnalyzer()
                    
                    # 分析代码模式
                    ai_analysis = self.openai_analyzer.analyze_code_patterns(
                        analysis_result['patterns'], keywords
                    )
                    
                    # 生成变更总结
                    summary = self.openai_analyzer.summarize_changes(
                        analysis_result['all_changes'][:20], keywords  # 限制变更数量
                    )
                    ai_analysis['summary'] = summary
                    
                    progress.update(task5, description="✅ AI分析完成")
                    
                except Exception as e:
                    progress.update(task5, description=f"⚠️ AI分析失败: {e}")
                    ai_analysis = {"error": str(e)}
            
            # 生成修改模板
            task6 = progress.add_task("正在生成修改模板...", total=None)
            template = self.template_generator.generate_modification_template(
                analysis_result['patterns'], ai_analysis, keywords
            )
            progress.update(task6, description="✅ 修改模板生成完成")
        
        # 整合结果
        results = {
            "repository": repo_path,
            "keywords": keywords,
            "total_commits": len(commits),
            "commits": [self._commit_to_dict(c) for c in commits],
            "analysis": analysis_result,
            "ai_analysis": ai_analysis,
            "template": self._template_to_dict(template)
        }
        
        # 保存结果
        if output_file:
            self._save_results(results, output_file)
        
        return results
    
    def _commit_to_dict(self, commit: CommitInfo) -> Dict[str, Any]:
        """将提交信息转换为字典"""
        return {
            "hash": commit.hash,
            "message": commit.message,
            "author": commit.author,
            "date": commit.date.isoformat(),
            "files_changed": commit.files_changed,
            "insertions": commit.insertions,
            "deletions": commit.deletions
        }
    
    def _template_to_dict(self, template) -> Dict[str, Any]:
        """将模板转换为字典"""
        return {
            "name": template.name,
            "description": template.description,
            "steps": template.steps,
            "code_templates": template.code_templates,
            "file_patterns": template.file_patterns,
            "variables": template.variables,
            "examples": template.examples
        }
    
    def _save_results(self, results: Dict[str, Any], output_file: str):
        """保存分析结果"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            console.print(f"✅ 结果已保存到: {output_file}")
        except Exception as e:
            console.print(f"❌ 保存结果失败: {e}")

def display_results(results: Dict[str, Any]):
    """显示分析结果"""
    if "error" in results:
        console.print(Panel(f"❌ 错误: {results['error']}", style="red"))
        return
    
    # 显示基本信息
    info_table = Table(title="分析概要")
    info_table.add_column("项目", style="cyan")
    info_table.add_column("值", style="white")
    
    info_table.add_row("仓库路径", results["repository"])
    info_table.add_row("关键词", ", ".join(results["keywords"]))
    info_table.add_row("分析提交数", str(results["total_commits"]))
    info_table.add_row("代码变更数", str(results["analysis"]["total_changes"]))
    
    console.print(info_table)
    console.print()
    
    # 显示提交记录
    commits_table = Table(title="相关提交记录")
    commits_table.add_column("提交哈希", style="yellow")
    commits_table.add_column("提交消息", style="white")
    commits_table.add_column("作者", style="green")
    commits_table.add_column("修改文件数", style="cyan")
    
    for commit in results["commits"][:10]:  # 显示前10个
        commits_table.add_row(
            commit["hash"][:8],
            commit["message"][:50] + "..." if len(commit["message"]) > 50 else commit["message"],
            commit["author"],
            str(len(commit["files_changed"]))
        )
    
    console.print(commits_table)
    console.print()
    
    # 显示变更模式
    if results["analysis"]["patterns"]:
        patterns_table = Table(title="识别的变更模式")
        patterns_table.add_column("模式类型", style="magenta")
        patterns_table.add_column("频率", style="cyan")
        patterns_table.add_column("描述", style="white")
        patterns_table.add_column("影响文件", style="green")
        
        for pattern in results["analysis"]["patterns"]:
            patterns_table.add_row(
                pattern["pattern_type"],
                str(pattern["frequency"]),
                pattern["description"],
                str(len(pattern["files_affected"]))
            )
        
        console.print(patterns_table)
        console.print()
    
    # 显示AI分析结果
    if "ai_analysis" in results and "error" not in results["ai_analysis"]:
        ai_analysis = results["ai_analysis"]
        
        if "summary" in ai_analysis:
            console.print(Panel(ai_analysis["summary"], title="AI分析总结", style="blue"))
            console.print()
        
        if "main_purpose" in ai_analysis:
            console.print(f"🎯 主要目的: {ai_analysis['main_purpose']}")
        
        if "modification_strategy" in ai_analysis:
            console.print(f"📋 修改策略: {ai_analysis['modification_strategy']}")
        
        console.print()
    
    # 显示修改模板
    template = results["template"]
    console.print(Panel(template["description"], title="📝 修改模板", style="green"))
    
    # 显示修改步骤
    steps_text = "\\n".join(f"{i}. {step}" for i, step in enumerate(template["steps"], 1))
    console.print(Panel(steps_text, title="📋 修改步骤", style="yellow"))
    
    # 显示代码模板（如果有）
    if template["code_templates"]:
        template_name = list(template["code_templates"].keys())[0]
        template_code = template["code_templates"][template_name]
        
        syntax = Syntax(template_code, "python", theme="monokai", line_numbers=True)
        console.print(Panel(syntax, title=f"💻 代码模板 ({template_name})", style="cyan"))

@click.command()
@click.option('--repo', '-r', required=True, help='Git仓库路径')
@click.option('--keywords', '-k', required=True, help='搜索关键词，用逗号分隔')
@click.option('--max-commits', '-m', default=50, help='最大分析提交数量')
@click.option('--no-ai', is_flag=True, help='禁用AI分析')
@click.option('--output', '-o', help='输出文件路径')
@click.option('--template-only', is_flag=True, help='只生成模板，不显示详细分析')
def main(repo, keywords, max_commits, no_ai, output, template_only):
    """
    Git提交记录分析工具
    
    根据关键词分析Git提交记录，生成代码修改方案
    """
    console.print(Panel("🔍 Git Commit Analyzer", style="bold blue"))
    console.print()
    
    # 验证配置
    if not no_ai and not config.validate():
        console.print("❌ 配置验证失败，将禁用AI分析功能")
        no_ai = True
    
    # 解析关键词
    keyword_list = [kw.strip() for kw in keywords.split(',')]
    
    # 验证仓库路径
    if not os.path.exists(repo):
        console.print(f"❌ 仓库路径不存在: {repo}")
        return
    
    try:
        # 创建分析器
        analyzer = GitCommitAnalyzer()
        
        # 执行分析
        results = analyzer.analyze_repository(
            repo_path=repo,
            keywords=keyword_list,
            max_commits=max_commits,
            use_ai=not no_ai,
            output_file=output
        )
        
        # 显示结果
        if template_only:
            # 只显示模板
            template = results["template"]
            console.print(Panel(template["description"], title="📝 修改模板", style="green"))
            
            steps_text = "\\n".join(f"{i}. {step}" for i, step in enumerate(template["steps"], 1))
            console.print(Panel(steps_text, title="📋 修改步骤", style="yellow"))
        else:
            # 显示完整结果
            display_results(results)
        
        # 询问是否导出模板
        if not output:
            if Confirm.ask("是否导出模板到文件?"):
                output_path = Prompt.ask("请输入导出路径", default="modification_template.json")
                analyzer.template_generator.export_template(
                    analyzer.template_generator.generate_modification_template(
                        results["analysis"]["patterns"],
                        results.get("ai_analysis", {}),
                        keyword_list
                    ),
                    output_path
                )
        
    except KeyboardInterrupt:
        console.print("\\n⚠️ 用户中断操作")
    except Exception as e:
        console.print(f"❌ 分析过程中出现错误: {e}")
        raise

if __name__ == "__main__":
    main()
