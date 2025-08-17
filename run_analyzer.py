#!/usr/bin/env python3
"""
Git Commit Analyzer 快速启动脚本
"""
import os
import sys
from pathlib import Path

def main():
    """主函数"""
    # 添加src目录到Python路径
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    try:
        # 导入并运行主程序
        from main import main as analyzer_main
        analyzer_main()
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        print("💡 请确保已安装所有依赖: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ 运行失败: {e}")

if __name__ == "__main__":
    main()
