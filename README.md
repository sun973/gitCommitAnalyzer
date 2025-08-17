# Git Commit Analyzer

基于Git提交记录分析的代码修改方案生成工具

## 功能特点

- 🔍 **智能搜索**: 根据关键词搜索相关的Git提交记录
- 📊 **差异分析**: 深度分析代码差异，识别修改模式
- 🤖 **AI增强**: 集成OpenAI API进行智能代码模式分析
- 📝 **模板生成**: 自动生成通用的代码修改模板
- 🎨 **美观界面**: 提供丰富的命令行界面展示
- 📁 **多语言支持**: 支持Python、JavaScript、TypeScript、Java、C++等多种编程语言

## 核心功能

### 1. 提交记录索引与检索
- 基于关键词搜索Git提交记录
- 支持正则表达式匹配
- 提供提交统计信息

### 2. 代码差异分析
- 提取每个提交的代码变更
- 识别函数和类级别的修改
- 分析文件修改频率和模式

### 3. 修改模式识别
- 自动识别导入语句变更
- 函数签名修改检测
- 配置文件变更识别
- 测试文件修改分析

### 4. 代码模板生成
- 为不同编程语言生成专用模板
- 支持Jinja2模板引擎
- 可自定义模板变量

## 安装方式

### 环境要求
- Python 3.8+
- Git

### 安装步骤

1. **克隆仓库**
```bash
git clone <repository-url>
cd gitCommitAnalyzer
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

或者使用pip安装:
```bash
pip install -e .
```

3. **配置环境变量**

创建 `.env` 文件（可以从 `.env.example` 复制）:
```bash
# OpenAI API 配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# 分析参数配置
MAX_COMMITS=50
MAX_FILE_SIZE=10000
```

## 使用方法

### 基本用法

```bash
python -m src.main --repo /path/to/your/repo --keywords "bug,fix,security"
```

### 命令行参数

- `--repo, -r`: Git仓库路径（必需）
- `--keywords, -k`: 搜索关键词，用逗号分隔（必需）
- `--max-commits, -m`: 最大分析提交数量（默认50）
- `--no-ai`: 禁用AI分析功能
- `--output, -o`: 指定输出文件路径
- `--template-only`: 只显示生成的模板

### 使用示例

**1. 分析安全相关提交**
```bash
python -m src.main -r ./my-project -k "security,vulnerability,fix"
```

**2. 分析性能优化提交并保存结果**
```bash
python -m src.main -r ./my-project -k "performance,optimize" -o analysis_result.json
```

**3. 仅生成修改模板**
```bash
python -m src.main -r ./my-project -k "refactor" --template-only
```

**4. 禁用AI分析（节省API调用）**
```bash
python -m src.main -r ./my-project -k "database" --no-ai
```

## 输出说明

工具会生成以下输出：

### 1. 分析概要
- 仓库信息
- 关键词匹配结果
- 分析的提交数量
- 代码变更统计

### 2. 提交记录表格
- 提交哈希
- 提交消息
- 作者信息
- 修改文件数量

### 3. 变更模式识别
- 模式类型（导入、函数、配置等）
- 出现频率
- 影响范围

### 4. AI分析结果（可选）
- 变更总结
- 主要目的分析
- 修改策略建议

### 5. 代码修改模板
- 详细的修改步骤
- 针对性的代码模板
- 最佳实践建议

## 配置说明

### OpenAI API配置

如果要使用AI增强功能，需要配置OpenAI API：

1. 获取OpenAI API密钥
2. 在`.env`文件中设置`OPENAI_API_KEY`
3. 可选：自定义API基础URL和模型

### 高级配置

在`src/config.py`中可以调整以下参数：

- `MAX_COMMITS`: 最大分析提交数量
- `MAX_FILE_SIZE`: 最大文件大小限制
- `OPENAI_MODEL`: OpenAI模型选择

## 支持的文件类型

工具支持多种编程语言和文件类型：

- **Python** (`.py`)
- **JavaScript** (`.js`)
- **TypeScript** (`.ts`)
- **Java** (`.java`)
- **C++** (`.cpp`, `.cc`)
- **C** (`.c`)
- **配置文件** (`.json`, `.yml`, `.yaml`, `.xml`, `.ini`)

## 高级功能

### 自定义模板

可以通过修改`src/template_generator.py`来自定义模板生成逻辑：

```python
def _create_custom_template(self, patterns):
    return """
    # 自定义模板
    {{custom_variable}}
    """
```

### 扩展分析器

可以通过继承`DiffAnalyzer`类来添加自定义分析规则：

```python
class CustomDiffAnalyzer(DiffAnalyzer):
    def _analyze_custom_pattern(self, changes):
        # 自定义分析逻辑
        pass
```

## 故障排除

### 常见问题

**1. Git仓库无法访问**
- 确保提供的路径是有效的Git仓库
- 检查文件权限

**2. OpenAI API调用失败**
- 验证API密钥是否正确
- 检查网络连接
- 确认API额度

**3. 内存使用过多**
- 减少`MAX_COMMITS`参数
- 设置`MAX_FILE_SIZE`限制

### 调试模式

在`.env`文件中设置`DEBUG=true`启用详细日志输出。

## 性能优化建议

1. **限制分析范围**: 使用`--max-commits`参数控制分析的提交数量
2. **禁用AI分析**: 对于大型仓库，使用`--no-ai`参数节省时间
3. **筛选关键词**: 使用更精确的关键词减少无关提交
4. **定期清理**: 定期清理分析缓存和临时文件

## 贡献指南

欢迎贡献代码和建议！

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 许可证

本项目采用MIT许可证。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交Issue
- 发起Discussion

---

**注意**: 使用AI功能需要有效的OpenAI API密钥。首次使用建议先用`--no-ai`参数测试基本功能。
