#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel/CSV数据分析工具
功能：多文件合并、数据筛选、统计分析
"""

import pandas as pd
import os
from pathlib import Path
from datetime import datetime


class ExcelAnalyzer:
    """Excel数据分析器"""
    
    def __init__(self, input_dir="Input", output_dir="Output"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.merged_df = None
        
    def load_and_merge_files(self):
        """读取并合并Input文件夹中的所有Excel文件"""
        excel_files = list(self.input_dir.glob("*.xlsx"))
        excel_files.extend(list(self.input_dir.glob("*.xls")))
        
        if not excel_files:
            raise ValueError(f"在 {self.input_dir} 中未找到Excel文件")
        
        print(f"找到 {len(excel_files)} 个Excel文件:")
        for f in excel_files:
            print(f"  - {f.name}")
        
        dataframes = []
        for file_path in excel_files:
            try:
                # 读取Excel文件（尝试读取第一个sheet）
                df = pd.read_excel(file_path)
                # 添加来源文件列
                df['_Source_File'] = file_path.name
                dataframes.append(df)
                print(f"  成功读取: {file_path.name} ({len(df)} 行)")
            except Exception as e:
                print(f"  警告: 读取 {file_path.name} 时出错: {e}")
        
        if not dataframes:
            raise ValueError("没有成功读取任何文件")
        
        # 合并所有DataFrame
        self.merged_df = pd.concat(dataframes, ignore_index=True, sort=False)
        print(f"\n合并完成: 总计 {len(self.merged_df)} 行数据")
        return self.merged_df
    
    def save_merged_file(self, filename=None):
        """保存合并后的文件"""
        if self.merged_df is None:
            raise ValueError("请先执行load_and_merge_files()")
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"merged_data_{timestamp}"
        
        # 检查数据大小，决定保存格式
        max_excel_rows = 1048576
        total_rows = len(self.merged_df)
        
        if total_rows > max_excel_rows:
            # 数据太大，保存为CSV
            csv_filename = filename if filename.endswith('.csv') else filename.replace('.xlsx', '') + '.csv'
            output_path = self.output_dir / csv_filename
            self.merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"\n数据量过大 ({total_rows:,} 行 > Excel最大限制 {max_excel_rows:,} 行)")
            print(f"合并文件已保存为CSV格式: {output_path}")
        else:
            # 数据适中，保存为Excel
            excel_filename = filename if filename.endswith('.xlsx') else filename + '.xlsx'
            output_path = self.output_dir / excel_filename
            self.merged_df.to_excel(output_path, index=False, engine='openpyxl')
            print(f"\n合并文件已保存至: {output_path}")
        
        return output_path
    
    def analyze_column(self, column_name):
        """分析指定列的数据"""
        if self.merged_df is None:
            raise ValueError("请先执行load_and_merge_files()")
        
        if column_name not in self.merged_df.columns:
            print(f"警告: 列 '{column_name}' 不存在于数据中")
            print(f"可用列: {', '.join(self.merged_df.columns.tolist())}")
            return None
        
        series = self.merged_df[column_name]
        total_count = len(series)
        non_null_count = series.notna().sum()
        null_count = series.isna().sum()
        
        # 如果是数值型，计算统计信息
        if pd.api.types.is_numeric_dtype(series):
            stats = {
                'total_count': total_count,
                'non_null_count': non_null_count,
                'null_count': null_count,
                'null_percentage': (null_count / total_count * 100) if total_count > 0 else 0,
                'mean': series.mean(),
                'median': series.median(),
                'min': series.min(),
                'max': series.max(),
                'sum': series.sum(),
                'std': series.std()
            }
            value_counts = series.value_counts().head(20)
        else:
            # 如果是文本型或其他类型
            value_counts = series.value_counts()
            stats = {
                'total_count': total_count,
                'non_null_count': non_null_count,
                'null_count': null_count,
                'null_percentage': (null_count / total_count * 100) if total_count > 0 else 0,
                'unique_count': series.nunique(),
            }
        
        return {
            'column_name': column_name,
            'stats': stats,
            'value_counts': value_counts
        }
    
    def generate_report(self, columns_to_analyze):
        """生成分析报告"""
        if self.merged_df is None:
            raise ValueError("请先执行load_and_merge_files()")
        
        print("\n" + "="*80)
        print("数据分析报告")
        print("="*80)
        
        # 基本信息
        print(f"\n【数据概览】")
        print(f"总行数: {len(self.merged_df):,}")
        print(f"总列数: {len(self.merged_df.columns)}")
        print(f"\n所有列名:")
        for i, col in enumerate(self.merged_df.columns, 1):
            print(f"  {i}. {col}")
        
        # 分析指定列
        report_results = {}
        for col in columns_to_analyze:
            print(f"\n{'='*80}")
            print(f"【{col} 分析】")
            print("="*80)
            
            analysis = self.analyze_column(col)
            if analysis:
                report_results[col] = analysis
                
                stats = analysis['stats']
                print(f"\n统计信息:")
                for key, value in stats.items():
                    if isinstance(value, float):
                        if 'percentage' in key or 'percentage' in key:
                            print(f"  {key}: {value:.2f}%")
                        else:
                            print(f"  {key}: {value:,.2f}")
                    else:
                        print(f"  {key}: {value:,}" if isinstance(value, (int, float)) else f"  {key}: {value}")
                
                print(f"\n值分布 (Top 20):")
                value_counts = analysis['value_counts']
                total = stats['non_null_count']
                print(f"{'值':<40} {'个数':<15} {'占比':<15}")
                print("-"*70)
                for value, count in value_counts.items():
                    percentage = (count / total * 100) if total > 0 else 0
                    value_str = str(value)[:38]  # 限制显示长度
                    print(f"{value_str:<40} {count:<15,} {percentage:>14.2f}%")
        
        # 生成摘要
        print(f"\n{'='*80}")
        print("【重点摘要】")
        print("="*80)
        self._generate_summary(report_results)
        
        return report_results
    
    def _generate_summary(self, report_results):
        """生成重点摘要"""
        summary_points = []
        
        for col, analysis in report_results.items():
            stats = analysis['stats']
            value_counts = analysis['value_counts']
            
            summary_points.append(f"\n• {col}:")
            
            if pd.api.types.is_numeric_dtype(self.merged_df[col]):
                summary_points.append(f"  - 总计: {stats['sum']:,.2f}" if 'sum' in stats else "")
                summary_points.append(f"  - 平均值: {stats['mean']:,.2f}" if 'mean' in stats else "")
                summary_points.append(f"  - 最大值: {stats['max']:,.2f}" if 'max' in stats else "")
                summary_points.append(f"  - 最小值: {stats['min']:,.2f}" if 'min' in stats else "")
            else:
                top_value = value_counts.index[0] if len(value_counts) > 0 else None
                top_count = value_counts.iloc[0] if len(value_counts) > 0 else 0
                top_pct = (top_count / stats['non_null_count'] * 100) if stats['non_null_count'] > 0 else 0
                summary_points.append(f"  - 最多值: {top_value} ({top_count:,} 个, {top_pct:.2f}%)")
                summary_points.append(f"  - 唯一值数量: {stats['unique_count']:,}" if 'unique_count' in stats else "")
            
            if stats['null_count'] > 0:
                summary_points.append(f"  - 缺失值: {stats['null_count']:,} 个 ({stats['null_percentage']:.2f}%)")
        
        for point in summary_points:
            if point:  # 只打印非空行
                print(point)
        
        # 保存报告到文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"analysis_report_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("数据分析报告\n")
            f.write("="*80 + "\n\n")
            for point in summary_points:
                if point:
                    f.write(point + "\n")
        print(f"\n报告已保存至: {report_file}")


def main():
    """主函数"""
    # 创建分析器实例
    analyzer = ExcelAnalyzer()
    
    try:
        # 1. 合并文件
        print("开始合并文件...")
        analyzer.load_and_merge_files()
        
        # 2. 保存合并文件
        print("\n保存合并文件...")
        analyzer.save_merged_file("merged_data")
        
        # 3. 分析指定列
        columns_to_analyze = [
            'Order Status',
            'Total agency commission',
            'Attribution type'
        ]
        
        print("\n开始分析数据...")
        analyzer.generate_report(columns_to_analyze)
        
        print("\n" + "="*80)
        print("所有任务完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

