from setuptools import setup, find_packages

setup(
    name="git-commit-analyzer",
    version="1.0.0",
    description="基于Git提交记录分析的代码修改方案生成工具",
    author="开发者",
    packages=find_packages(),
    install_requires=[
        "GitPython==3.1.40",
        "openai==1.6.1",
        "click==8.1.7",
        "rich==13.7.0",
        "python-dotenv==1.0.0",
        "colorama==0.4.6",
        "tqdm==4.66.1",
        "jinja2==3.1.2",
    ],
    entry_points={
        'console_scripts': [
            'git-analyzer=src.main:main',
        ],
    },
    python_requires='>=3.8',
)
