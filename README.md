# 重复文件查找和删除工具

一个强大的 Python 工具，用于在 Windows 系统上查找和删除重复文件。该工具使用 Everything (es.exe) 命令行工具进行高效的文件搜索。

## 功能特性

- 🔍 **快速扫描**：使用 Everything 索引进行超快速文件搜索
- 📋 **灵活匹配**：支持按文件名匹配查找重复文件
- 🎯 **智能过滤**：自动排除目标目录内的文件，避免误删
- 🌍 **中文支持**：完全支持中文文件名和路径
- 🧪 **模拟模式**：使用 `--dry-run` 预览将删除的文件
- 🗑️ **安全删除**：支持实际删除或仅列出重复文件
- 📊 **详细报告**：生成删除结果报告

## 系统要求

- Windows 系统
- Python 3.7+
- Everything 命令行工具 (es.exe)

## 安装

### 1. 安装 Everything

从 [Everything 官网](https://www.voidtools.com/) 下载并安装 Everything。

### 2. 配置 es.exe 路径

编辑 `find_duplicates.py` 文件，修改 `ES_PATH` 变量为您的 es.exe 路径：

```python
ES_PATH = r"C:\Program Files\Everything\es.exe"  # 修改为您的路径
```

### 3. 安装依赖

该脚本仅使用 Python 标准库，无需额外依赖。

## 使用方法

### 基本用法

```bash
python find_duplicates.py <目录路径>
```

### 示例

```bash
# 扫描 D:\download\edge 目录，列出所有重复文件
python find_duplicates.py D:\download\edge

# 模拟删除（预览将删除的文件）
python find_duplicates.py D:\download\edge --dry-run

# 实际删除重复文件
python find_duplicates.py D:\download\edge --delete
```

## 命令行选项

| 选项 | 说明 |
|------|------|
| `--dry-run` | 模拟模式，显示将删除的文件但不实际删除 |
| `--delete` | 实际删除找到的重复文件 |

## 工作原理

1. **扫描目录**：遍历指定目录下的所有文件
2. **搜索重复**：对每个文件使用 Everything 搜索同名文件
3. **过滤结果**：排除目标目录内的文件和当前文件本身
4. **生成报告**：列出所有有备份的文件
5. **删除操作**：根据用户选择删除或模拟删除

## 输出文件

- `duplicates_result.txt`：包含所有找到的重复文件列表

## 技术细节

### 编码处理

该工具特别处理了 Windows 中文环境的编码问题：
- 使用 GBK 编码与 Everything 通信
- 使用 UTF-8 编码处理控制台输出
- 自动处理特殊 Unicode 字符（如非破坏空格）

### 子进程通信

为了正确传递中文字符给 es.exe，使用了 `shell=True` 参数：

```python
cmd = f'"{ES_PATH}" "{query}"'
result = subprocess.run(cmd, capture_output=True, shell=True)
```

## 注意事项

⚠️ **重要提示**：
- 使用 `--delete` 选项前，请先用 `--dry-run` 预览结果
- 确保您有足够的权限删除文件
- 建议在重要操作前备份数据
- 该工具仅删除在其他位置有备份的文件

## 常见问题

### Q: 为什么找不到某些中文文件？
A: 确保 Everything 已正确安装并建立了索引。可以在 Everything GUI 中搜索该文件进行验证。

### Q: 如何修改匹配逻辑？
A: 编辑 `find_duplicates.py` 中的 `find_duplicates()` 函数，修改文件过滤逻辑。

### Q: 可以按文件大小匹配吗？
A: 可以。修改 `find_duplicates()` 函数中的过滤条件，添加文件大小比较。

## 许可证

MIT License

## 作者

Created with ❤️ for efficient file management
