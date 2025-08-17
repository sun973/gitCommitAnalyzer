"""
Git 提交记录分析模块
"""
import os
import re
from typing import List, Dict, Optional, Tuple
from git import Repo, Commit
from dataclasses import dataclass
from datetime import datetime

@dataclass
class CommitInfo:
    """提交信息数据类"""
    hash: str
    message: str
    author: str
    date: datetime
    files_changed: List[str]
    insertions: int
    deletions: int

@dataclass 
class FileDiff:
    """文件差异数据类"""
    file_path: str
    old_content: str
    new_content: str
    diff_text: str

class GitAnalyzer:
    """Git分析器"""
    
    def __init__(self, repo_path: str):
        """
        初始化Git分析器
        
        Args:
            repo_path: Git仓库路径
        """
        self.repo_path = repo_path
        try:
            self.repo = Repo(repo_path)
        except Exception as e:
            raise ValueError(f"无法打开Git仓库: {repo_path}, 错误: {e}")
    
    def search_commits(self, keywords: List[str], max_commits: int = 50) -> List[CommitInfo]:
        """
        根据关键词搜索提交记录
        
        Args:
            keywords: 搜索关键词列表
            max_commits: 最大返回提交数量
            
        Returns:
            匹配的提交信息列表
        """
        matching_commits = []
        keyword_pattern = '|'.join(re.escape(kw) for kw in keywords)
        regex = re.compile(keyword_pattern, re.IGNORECASE)
        
        try:
            commits = list(self.repo.iter_commits(max_count=max_commits * 3))  # 获取更多提交以便筛选
            
            for commit in commits:
                # 检查提交消息是否包含关键词
                if regex.search(commit.message):
                    commit_info = self._extract_commit_info(commit)
                    matching_commits.append(commit_info)
                    
                    if len(matching_commits) >= max_commits:
                        break
                        
        except Exception as e:
            print(f"搜索提交记录时出错: {e}")
            
        return matching_commits
    
    def _extract_commit_info(self, commit: Commit) -> CommitInfo:
        """
        提取提交信息
        
        Args:
            commit: Git提交对象
            
        Returns:
            提交信息
        """
        files_changed = []
        insertions = 0
        deletions = 0
        
        try:
            # 获取提交的统计信息
            stats = commit.stats
            insertions = stats.total['insertions']
            deletions = stats.total['deletions']
            files_changed = list(stats.files.keys())
        except:
            # 如果无法获取统计信息，使用默认值
            pass
            
        return CommitInfo(
            hash=commit.hexsha,
            message=commit.message.strip(),
            author=str(commit.author),
            date=datetime.fromtimestamp(commit.committed_date),
            files_changed=files_changed,
            insertions=insertions,
            deletions=deletions
        )
    
    def get_commit_diff(self, commit_hash: str) -> List[FileDiff]:
        """
        获取提交的代码差异
        
        Args:
            commit_hash: 提交哈希
            
        Returns:
            文件差异列表
        """
        try:
            commit = self.repo.commit(commit_hash)
            parent = commit.parents[0] if commit.parents else None
            
            if not parent:
                return self._get_initial_commit_diff(commit)
            
            diffs = commit.diff(parent, create_patch=True)
            file_diffs = []
            
            for diff in diffs:
                if diff.a_path and diff.b_path:
                    file_diff = self._create_file_diff(diff, parent, commit)
                    if file_diff:
                        file_diffs.append(file_diff)
                        
            return file_diffs
            
        except Exception as e:
            print(f"获取提交差异时出错: {e}")
            return []
    
    def _create_file_diff(self, diff, parent_commit: Commit, commit: Commit) -> Optional[FileDiff]:
        """
        创建文件差异对象
        
        Args:
            diff: Git差异对象
            parent_commit: 父提交
            commit: 当前提交
            
        Returns:
            文件差异对象
        """
        try:
            file_path = diff.a_path or diff.b_path
            
            # 获取文件内容
            old_content = ""
            new_content = ""
            
            if diff.a_blob:
                try:
                    old_content = diff.a_blob.data_stream.read().decode('utf-8')
                except:
                    old_content = "[无法解码文件内容]"
                    
            if diff.b_blob:
                try:
                    new_content = diff.b_blob.data_stream.read().decode('utf-8')
                except:
                    new_content = "[无法解码文件内容]"
            
            # 获取差异文本
            diff_text = str(diff) if hasattr(diff, '__str__') else ""
            
            return FileDiff(
                file_path=file_path,
                old_content=old_content,
                new_content=new_content,
                diff_text=diff_text
            )
            
        except Exception as e:
            print(f"创建文件差异时出错: {e}")
            return None
    
    def _get_initial_commit_diff(self, commit: Commit) -> List[FileDiff]:
        """
        获取初始提交的差异（没有父提交的情况）
        
        Args:
            commit: Git提交对象
            
        Returns:
            文件差异列表
        """
        file_diffs = []
        
        try:
            for item in commit.tree.traverse():
                if item.type == 'blob':  # 文件
                    try:
                        content = item.data_stream.read().decode('utf-8')
                        file_diff = FileDiff(
                            file_path=item.path,
                            old_content="",
                            new_content=content,
                            diff_text=f"+++ {item.path}\n" + "\n".join(f"+{line}" for line in content.splitlines())
                        )
                        file_diffs.append(file_diff)
                    except:
                        continue
                        
        except Exception as e:
            print(f"获取初始提交差异时出错: {e}")
            
        return file_diffs
    
    def get_file_history(self, file_path: str, max_commits: int = 20) -> List[CommitInfo]:
        """
        获取特定文件的提交历史
        
        Args:
            file_path: 文件路径
            max_commits: 最大提交数量
            
        Returns:
            文件的提交历史
        """
        try:
            commits = list(self.repo.iter_commits(paths=file_path, max_count=max_commits))
            return [self._extract_commit_info(commit) for commit in commits]
        except Exception as e:
            print(f"获取文件历史时出错: {e}")
            return []
