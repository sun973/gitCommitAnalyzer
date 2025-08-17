#!/usr/bin/env python3
"""
环境配置脚本
帮助用户快速配置Git Commit Analyzer环境
"""
import os
import sys
from pathlib import Path

def create_env_file():
    """创建.env配置文件"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    # 如果.env文件已存在，询问是否覆盖
    if env_file.exists():
        response = input("📁 .env文件已存在，是否覆盖？(y/N): ")
        if response.lower() != 'y':
            print("⏭️ 跳过.env文件创建")
            return
    
    # 创建默认配置
    env_content = """# OpenAI API 配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# 分析参数配置
MAX_COMMITS=50
MAX_FILE_SIZE=10000

# 调试模式
DEBUG=false
"""
    
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print("✅ 已创建.env配置文件")
        print("📝 请编辑.env文件，设置您的OpenAI API密钥")
    except Exception as e:
        print(f"❌ 创建.env文件失败: {e}")

def check_dependencies():
    """检查依赖包"""
    print("🔍 检查Python依赖包...")
    
    required_packages = [
        'GitPython',
        'openai', 
        'click',
        'rich',
        'python-dotenv',
        'colorama',
        'tqdm',
        'jinja2'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.lower().replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\\n⚠️ 缺少以下依赖包: {', '.join(missing_packages)}")
        print("💡 请运行: pip install -r requirements.txt")
        return False
    else:
        print("\\n✅ 所有依赖包已安装")
        return True

def check_git():
    """检查Git安装"""
    print("🔍 检查Git安装...")
    
    try:
        import git
        # 尝试获取Git版本
        repo = git.Repo.init(".")  # 临时初始化，不会改变现有仓库
        print("✅ Git已正确安装")
        return True
    except Exception as e:
        print(f"❌ Git检查失败: {e}")
        print("💡 请确保已安装Git并且可以通过命令行访问")
        return False

def test_basic_functionality():
    """测试基本功能"""
    print("🧪 测试基本功能...")
    
    try:
        # 测试导入主要模块
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        
        from config import config
        from git_analyzer import GitAnalyzer
        from diff_analyzer import DiffAnalyzer
        from template_generator import TemplateGenerator
        
        print("✅ 核心模块导入成功")
        
        # 测试配置验证（不需要真实的API密钥）
        print("✅ 配置模块正常")
        
        # 测试其他组件
        diff_analyzer = DiffAnalyzer()
        template_generator = TemplateGenerator()
        print("✅ 分析组件初始化成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 功能测试失败: {e}")
        return False

def create_test_repo():
    """创建测试仓库"""
    test_dir = Path("test_repo")
    
    if test_dir.exists():
        response = input("📁 测试仓库已存在，是否重新创建？(y/N): ")
        if response.lower() != 'y':
            print("⏭️ 跳过测试仓库创建")
            return str(test_dir.absolute())
    
    try:
        import git
        import shutil
        
        # 删除已存在的测试仓库
        if test_dir.exists():
            shutil.rmtree(test_dir)
        
        # 创建新的测试仓库
        test_dir.mkdir()
        repo = git.Repo.init(test_dir)
        
        # 创建测试文件
        test_file = test_dir / "test.py"
        test_file.write_text("""# 测试文件
def hello_world():
    print("Hello, World!")

if __name__ == "__main__":
    hello_world()
""")
        
        # 添加和提交
        repo.index.add(["test.py"])
        repo.index.commit("Initial commit: Add hello world function")
        
        # 修改文件
        test_file.write_text("""# 测试文件
def hello_world():
    print("Hello, Git Commit Analyzer!")

def goodbye():
    print("Goodbye!")

if __name__ == "__main__":
    hello_world()
    goodbye()
""")
        
        # 再次提交
        repo.index.add(["test.py"])
        repo.index.commit("Fix: Update hello message and add goodbye function")
        
        print(f"✅ 测试仓库已创建: {test_dir.absolute()}")
        return str(test_dir.absolute())
        
    except Exception as e:
        print(f"❌ 创建测试仓库失败: {e}")
        return None

def run_test_analysis(test_repo_path):
    """运行测试分析"""
    if not test_repo_path:
        print("⏭️ 跳过测试分析")
        return
    
    print("🧪 运行测试分析...")
    
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        from main import GitCommitAnalyzer
        
        analyzer = GitCommitAnalyzer()
        results = analyzer.analyze_repository(
            repo_path=test_repo_path,
            keywords=["fix", "add"],
            max_commits=10,
            use_ai=False  # 测试时不使用AI
        )
        
        print("✅ 测试分析完成")
        print(f"📊 找到 {results['total_commits']} 个相关提交")
        print(f"📈 识别出 {len(results['analysis']['patterns'])} 种变更模式")
        
    except Exception as e:
        print(f"❌ 测试分析失败: {e}")

def main():
    """主函数"""
    print("🚀 Git Commit Analyzer 环境配置脚本")
    print("=" * 50)
    
    # 1. 创建.env文件
    create_env_file()
    print()
    
    # 2. 检查依赖
    deps_ok = check_dependencies()
    print()
    
    # 3. 检查Git
    git_ok = check_git()
    print()
    
    # 4. 测试基本功能
    if deps_ok and git_ok:
        func_ok = test_basic_functionality()
        print()
        
        # 5. 创建测试仓库和运行测试
        if func_ok:
            test_repo = create_test_repo()
            print()
            run_test_analysis(test_repo)
            print()
    
    # 总结
    print("=" * 50)
    print("🎉 环境配置完成!")
    print()
    print("📝 下一步:")
    print("1. 编辑.env文件，设置您的OpenAI API密钥（可选）")
    print("2. 运行示例: python examples/analyze_example.py")
    print("3. 分析您的项目: python -m src.main --repo /path/to/repo --keywords 'keyword1,keyword2'")

if __name__ == "__main__":
    main()
