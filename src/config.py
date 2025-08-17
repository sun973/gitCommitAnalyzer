"""
配置管理模块
"""
import os
from typing import Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """配置类"""
    
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.openai_base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        self.openai_model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
        self.max_commits = int(os.getenv('MAX_COMMITS', '50'))
        self.max_file_size = int(os.getenv('MAX_FILE_SIZE', '10000'))  # 最大文件大小（字符数）
        
    def validate(self) -> bool:
        """验证配置"""
        if not self.openai_api_key:
            print("错误: 请设置 OPENAI_API_KEY 环境变量")
            return False
        return True
    
    def get_openai_config(self) -> dict:
        """获取OpenAI配置"""
        return {
            'api_key': self.openai_api_key,
            'base_url': self.openai_base_url,
            'model': self.openai_model
        }

# 全局配置实例
config = Config()
