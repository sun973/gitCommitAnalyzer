"""
代码差异分析模块
"""
import re
from typing import List, Dict, Optional, Tuple, Set
from dataclasses import dataclass
from collections import defaultdict
from .git_analyzer import FileDiff, CommitInfo

@dataclass
class CodeChange:
    """代码变更数据类"""
    change_type: str  # 'addition', 'deletion', 'modification'
    file_path: str
    line_number: int
    old_code: str
    new_code: str
    context_before: List[str]
    context_after: List[str]
    function_name: Optional[str] = None
    class_name: Optional[str] = None

@dataclass
class ChangePattern:
    """变更模式数据类"""
    pattern_type: str
    frequency: int
    description: str
    examples: List[CodeChange]
    files_affected: Set[str]

class DiffAnalyzer:
    """代码差异分析器"""
    
    def __init__(self):
        self.function_pattern = re.compile(r'def\s+(\w+)\s*\(|function\s+(\w+)\s*\(|(\w+)\s*:\s*function', re.IGNORECASE)
        self.class_pattern = re.compile(r'class\s+(\w+)|interface\s+(\w+)|type\s+(\w+)\s*=', re.IGNORECASE)
        self.import_pattern = re.compile(r'import\s+|from\s+.+\s+import|#include|require\(')
        
    def analyze_commits(self, commits: List[CommitInfo], file_diffs: Dict[str, List[FileDiff]]) -> Dict[str, any]:
        """
        分析多个提交的代码变更
        
        Args:
            commits: 提交信息列表
            file_diffs: 提交哈希到文件差异的映射
            
        Returns:
            分析结果字典
        """
        all_changes = []
        file_stats = defaultdict(int)
        change_types = defaultdict(int)
        
        for commit in commits:
            commit_diffs = file_diffs.get(commit.hash, [])
            changes = self._extract_changes_from_diffs(commit_diffs)
            all_changes.extend(changes)
            
            # 统计文件修改频率
            for change in changes:
                file_stats[change.file_path] += 1
                change_types[change.change_type] += 1
        
        # 识别变更模式
        patterns = self._identify_patterns(all_changes)
        
        # 分析函数和类的变更
        function_changes = self._analyze_function_changes(all_changes)
        
        return {
            'total_changes': len(all_changes),
            'file_stats': dict(file_stats),
            'change_types': dict(change_types),
            'patterns': patterns,
            'function_changes': function_changes,
            'all_changes': all_changes
        }
    
    def _extract_changes_from_diffs(self, diffs: List[FileDiff]) -> List[CodeChange]:
        """
        从文件差异中提取代码变更
        
        Args:
            diffs: 文件差异列表
            
        Returns:
            代码变更列表
        """
        changes = []
        
        for diff in diffs:
            diff_changes = self._parse_diff_text(diff)
            changes.extend(diff_changes)
            
        return changes
    
    def _parse_diff_text(self, diff: FileDiff) -> List[CodeChange]:
        """
        解析差异文本
        
        Args:
            diff: 文件差异对象
            
        Returns:
            代码变更列表
        """
        changes = []
        
        if not diff.diff_text:
            return changes
            
        lines = diff.diff_text.split('\n')
        current_line = 0
        context_before = []
        
        for i, line in enumerate(lines):
            if line.startswith('@@'):
                # 解析行号信息
                match = re.search(r'-(\d+),?\d*\s+\+(\d+),?\d*', line)
                if match:
                    current_line = int(match.group(2))
                continue
                
            elif line.startswith('+') and not line.startswith('+++'):
                # 新增的代码
                code = line[1:]
                context_after = self._get_context_after(lines, i)
                
                change = CodeChange(
                    change_type='addition',
                    file_path=diff.file_path,
                    line_number=current_line,
                    old_code='',
                    new_code=code,
                    context_before=context_before[-3:],  # 最近3行上下文
                    context_after=context_after[:3],
                    function_name=self._find_function_name(context_before + [code]),
                    class_name=self._find_class_name(context_before + [code])
                )
                changes.append(change)
                current_line += 1
                
            elif line.startswith('-') and not line.startswith('---'):
                # 删除的代码
                code = line[1:]
                context_after = self._get_context_after(lines, i)
                
                change = CodeChange(
                    change_type='deletion',
                    file_path=diff.file_path,
                    line_number=current_line,
                    old_code=code,
                    new_code='',
                    context_before=context_before[-3:],
                    context_after=context_after[:3],
                    function_name=self._find_function_name(context_before + [code]),
                    class_name=self._find_class_name(context_before + [code])
                )
                changes.append(change)
                
            elif not line.startswith('+') and not line.startswith('-'):
                # 上下文代码
                context_before.append(line)
                current_line += 1
                
        return changes
    
    def _get_context_after(self, lines: List[str], current_index: int) -> List[str]:
        """获取当前行之后的上下文"""
        context = []
        for i in range(current_index + 1, min(current_index + 4, len(lines))):
            if not lines[i].startswith(('+', '-', '@')):
                context.append(lines[i])
        return context
    
    def _find_function_name(self, code_lines: List[str]) -> Optional[str]:
        """查找函数名"""
        for line in reversed(code_lines):
            match = self.function_pattern.search(line)
            if match:
                return match.group(1) or match.group(2) or match.group(3)
        return None
    
    def _find_class_name(self, code_lines: List[str]) -> Optional[str]:
        """查找类名"""
        for line in reversed(code_lines):
            match = self.class_pattern.search(line)
            if match:
                return match.group(1) or match.group(2) or match.group(3)
        return None
    
    def _identify_patterns(self, changes: List[CodeChange]) -> List[ChangePattern]:
        """
        识别变更模式
        
        Args:
            changes: 代码变更列表
            
        Returns:
            变更模式列表
        """
        patterns = []
        
        # 按变更类型分组
        grouped_changes = defaultdict(list)
        for change in changes:
            grouped_changes[change.change_type].append(change)
        
        # 分析导入语句变更
        import_pattern = self._analyze_import_changes(changes)
        if import_pattern:
            patterns.append(import_pattern)
        
        # 分析函数签名变更
        function_pattern = self._analyze_function_signature_changes(changes)
        if function_pattern:
            patterns.append(function_pattern)
        
        # 分析配置文件变更
        config_pattern = self._analyze_config_changes(changes)
        if config_pattern:
            patterns.append(config_pattern)
        
        # 分析测试文件变更
        test_pattern = self._analyze_test_changes(changes)
        if test_pattern:
            patterns.append(test_pattern)
        
        return patterns
    
    def _analyze_import_changes(self, changes: List[CodeChange]) -> Optional[ChangePattern]:
        """分析导入语句变更"""
        import_changes = [
            change for change in changes 
            if self.import_pattern.search(change.new_code or change.old_code)
        ]
        
        if len(import_changes) >= 2:
            return ChangePattern(
                pattern_type='import_changes',
                frequency=len(import_changes),
                description='导入语句修改模式',
                examples=import_changes[:3],
                files_affected={change.file_path for change in import_changes}
            )
        return None
    
    def _analyze_function_signature_changes(self, changes: List[CodeChange]) -> Optional[ChangePattern]:
        """分析函数签名变更"""
        function_changes = [
            change for change in changes 
            if change.function_name and ('def ' in change.new_code or 'function ' in change.new_code)
        ]
        
        if len(function_changes) >= 2:
            return ChangePattern(
                pattern_type='function_signature_changes',
                frequency=len(function_changes),
                description='函数签名修改模式',
                examples=function_changes[:3],
                files_affected={change.file_path for change in function_changes}
            )
        return None
    
    def _analyze_config_changes(self, changes: List[CodeChange]) -> Optional[ChangePattern]:
        """分析配置文件变更"""
        config_changes = [
            change for change in changes 
            if any(ext in change.file_path.lower() for ext in ['.json', '.yml', '.yaml', '.xml', '.ini', '.env'])
        ]
        
        if len(config_changes) >= 1:
            return ChangePattern(
                pattern_type='config_changes',
                frequency=len(config_changes),
                description='配置文件修改模式',
                examples=config_changes[:3],
                files_affected={change.file_path for change in config_changes}
            )
        return None
    
    def _analyze_test_changes(self, changes: List[CodeChange]) -> Optional[ChangePattern]:
        """分析测试文件变更"""
        test_changes = [
            change for change in changes 
            if any(keyword in change.file_path.lower() for keyword in ['test', 'spec', '__test__'])
        ]
        
        if len(test_changes) >= 1:
            return ChangePattern(
                pattern_type='test_changes',
                frequency=len(test_changes),
                description='测试文件修改模式',
                examples=test_changes[:3],
                files_affected={change.file_path for change in test_changes}
            )
        return None
    
    def _analyze_function_changes(self, changes: List[CodeChange]) -> Dict[str, int]:
        """分析函数级别的变更"""
        function_stats = defaultdict(int)
        
        for change in changes:
            if change.function_name:
                function_stats[change.function_name] += 1
                
        return dict(function_stats)
