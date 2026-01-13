# Excel/CSV数据分析工具

这是一个用于Excel/CSV文件合并和分析的工具，具有以下功能：
- 多文件合并
- 数据筛选和统计
- 自动生成分析报告

## 安装依赖

在运行脚本之前，请先安装所需的Python包：

```bash
pip3 install -r requirements.txt
```

或者直接安装：

```bash
pip3 install pandas openpyxl
```

## 使用方法

1. 将需要分析的Excel文件放置在 `Input` 文件夹中
2. 运行脚本：

```bash
python3 data_analyzer.py
```

3. 结果将保存在 `Output` 文件夹中：
   - `merged_data.xlsx` - 合并后的数据文件
   - `analysis_report_*.txt` - 分析报告

## 功能说明

脚本会自动：
1. 读取 `Input` 文件夹中的所有 `.xlsx` 和 `.xls` 文件
2. 合并所有数据到一个DataFrame
3. 分析以下字段：
   - Order Status
   - Total agency commission
   - Attribution type
4. 生成包含统计信息、占比和摘要的分析报告

## 注意事项

- 确保Excel文件的列名正确（脚本会尝试匹配指定的列名）
- 如果列名不完全匹配，脚本会在报告中显示可用的列名
- 所有输出文件将保存在 `Output` 文件夹中

