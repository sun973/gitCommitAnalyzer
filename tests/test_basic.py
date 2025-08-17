#!/usr/bin/env python3
"""
基本功能测试
"""
import os
import sys
import unittest
import tempfile
import shutil
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

class TestGitCommitAnalyzer(unittest.TestCase):
    """Git Commit Analyzer 测试类"""
    
    def setUp(self):
        """测试前置设置"""
        self.test_dir = tempfile.mkdtemp()
        self.test_repo_path = None
        
    def tearDown(self):
        """测试后清理"""
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def create_test_repo(self):
        """创建测试Git仓库"""
        try:
            import git
            
            repo_dir = os.path.join(self.test_dir, "test_repo")
            os.makedirs(repo_dir)
            
            repo = git.Repo.init(repo_dir)
            
            # 创建测试文件
            test_file = os.path.join(repo_dir, "test.py")
            with open(test_file, 'w') as f:
                f.write("""def hello():
    print("Hello")
""")
            
            repo.index.add(["test.py"])
            repo.index.commit("Initial commit")
            
            # 修改文件
            with open(test_file, 'w') as f:
                f.write("""def hello():
    print("Hello, World!")

def goodbye():
    print("Goodbye!")
""")
            
            repo.index.add(["test.py"])
            repo.index.commit("Fix: Update hello function and add goodbye")
            
            self.test_repo_path = repo_dir
            return True
            
        except Exception as e:
            print(f"创建测试仓库失败: {e}")
            return False
    
    def test_config_module(self):
        """测试配置模块"""
        try:
            from config import Config
            config = Config()
            self.assertIsNotNone(config)
            # 注意：这里不测试validate()，因为可能没有设置API密钥
        except ImportError:
            self.fail("无法导入config模块")
    
    def test_git_analyzer_init(self):
        """测试GitAnalyzer初始化"""
        if not self.create_test_repo():
            self.skipTest("无法创建测试仓库")
        
        try:
            from git_analyzer import GitAnalyzer
            analyzer = GitAnalyzer(self.test_repo_path)
            self.assertIsNotNone(analyzer.repo)
        except Exception as e:
            self.fail(f"GitAnalyzer初始化失败: {e}")
    
    def test_git_analyzer_search(self):
        """测试提交记录搜索"""
        if not self.create_test_repo():
            self.skipTest("无法创建测试仓库")
        
        try:
            from git_analyzer import GitAnalyzer
            analyzer = GitAnalyzer(self.test_repo_path)
            
            # 搜索包含"fix"的提交
            commits = analyzer.search_commits(["fix"], max_commits=10)
            self.assertGreaterEqual(len(commits), 1)
            
            # 验证提交信息结构
            if commits:
                commit = commits[0]
                self.assertIsNotNone(commit.hash)
                self.assertIsNotNone(commit.message)
                self.assertIsNotNone(commit.author)
                
        except Exception as e:
            self.fail(f"提交记录搜索失败: {e}")
    
    def test_diff_analyzer(self):
        """测试差异分析器"""
        try:
            from diff_analyzer import DiffAnalyzer
            analyzer = DiffAnalyzer()
            self.assertIsNotNone(analyzer)
            
            # 测试模式识别（空输入）
            patterns = analyzer._identify_patterns([])
            self.assertIsInstance(patterns, list)
            
        except Exception as e:
            self.fail(f"差异分析器测试失败: {e}")
    
    def test_template_generator(self):
        """测试模板生成器"""
        try:
            from template_generator import TemplateGenerator
            generator = TemplateGenerator()
            self.assertIsNotNone(generator)
            
            # 测试基本模板生成
            template = generator._create_general_template([])
            self.assertIsInstance(template, str)
            self.assertGreater(len(template), 0)
            
        except Exception as e:
            self.fail(f"模板生成器测试失败: {e}")
    
    def test_full_analysis_flow(self):
        """测试完整分析流程"""
        if not self.create_test_repo():
            self.skipTest("无法创建测试仓库")
        
        try:
            from git_analyzer import GitAnalyzer
            from diff_analyzer import DiffAnalyzer  
            from template_generator import TemplateGenerator
            
            # 1. 搜索提交
            git_analyzer = GitAnalyzer(self.test_repo_path)
            commits = git_analyzer.search_commits(["fix"], max_commits=5)
            
            # 2. 获取差异
            file_diffs = {}
            for commit in commits:
                diffs = git_analyzer.get_commit_diff(commit.hash)
                file_diffs[commit.hash] = diffs
            
            # 3. 分析差异
            diff_analyzer = DiffAnalyzer()
            analysis_result = diff_analyzer.analyze_commits(commits, file_diffs)
            
            # 4. 生成模板
            template_generator = TemplateGenerator()
            template = template_generator.generate_modification_template(
                analysis_result['patterns'], {}, ["fix"]
            )
            
            # 验证结果
            self.assertIsInstance(analysis_result, dict)
            self.assertIn('total_changes', analysis_result)
            self.assertIsNotNone(template)
            self.assertIsInstance(template.steps, list)
            
        except Exception as e:
            self.fail(f"完整分析流程测试失败: {e}")

class TestUtilities(unittest.TestCase):
    """工具函数测试"""
    
    def test_file_pattern_matching(self):
        """测试文件模式匹配"""
        test_files = [
            "src/main.py",
            "tests/test_basic.py", 
            "config/settings.json",
            "docs/README.md"
        ]
        
        python_files = [f for f in test_files if f.endswith('.py')]
        self.assertEqual(len(python_files), 2)
        
        config_files = [f for f in test_files if f.endswith('.json')]
        self.assertEqual(len(config_files), 1)

def run_tests():
    """运行测试"""
    print("🧪 运行基本功能测试...")
    
    # 创建测试套件
    suite = unittest.TestSuite()
    
    # 添加测试用例
    suite.addTest(unittest.makeSuite(TestGitCommitAnalyzer))
    suite.addTest(unittest.makeSuite(TestUtilities))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 返回测试结果
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
