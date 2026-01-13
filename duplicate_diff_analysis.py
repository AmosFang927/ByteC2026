#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重复记录差异分析工具
功能：分析 Order ID + Sub orderid 相同的记录之间有哪些字段不同
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


class DuplicateDiffAnalyzer:
    """重复记录差异分析器"""
    
    def __init__(self, input_file="Output/merged_data.csv", output_dir="Output"):
        self.input_file = Path(input_file)
        self.output_dir = Path(output_dir)
        self.df = None
        
    def load_data(self):
        """加载合并后的数据"""
        print("加载数据中...")
        self.df = pd.read_csv(self.input_file, low_memory=False)
        print(f"数据加载完成: {len(self.df):,} 行")
        return self.df
    
    def analyze_duplicate_differences(self):
        """分析重复记录的字段差异"""
        print("\n" + "="*80)
        print("【重复记录字段差异分析】")
        print("="*80)
        
        # 找出重复的记录
        duplicate_key = ['Order ID', 'Sub orderid']
        
        # 找出所有重复组
        duplicate_groups = self.df[self.df.duplicated(subset=duplicate_key, keep=False)]
        duplicate_groups = duplicate_groups.sort_values(by=duplicate_key)
        
        total_duplicate_records = len(duplicate_groups)
        print(f"\n重复记录总数: {total_duplicate_records:,}")
        
        # 统计每个字段的差异情况
        print("\n正在分析字段差异...")
        
        # 获取所有列
        all_columns = self.df.columns.tolist()
        exclude_columns = ['Order ID', 'Sub orderid']  # 排除用于分组的列
        check_columns = [col for col in all_columns if col not in exclude_columns]
        
        # 统计每个字段有差异的组数
        field_diff_stats = {}
        
        # 按 Order ID + Sub orderid 分组
        grouped = duplicate_groups.groupby(duplicate_key)
        total_groups = len(grouped)
        
        print(f"重复组数量: {total_groups:,}")
        
        # 初始化字段差异计数
        for col in check_columns:
            field_diff_stats[col] = {
                'diff_groups': 0,
                'same_groups': 0,
                'total_groups': 0
            }
        
        # 遍历每个重复组，检查字段差异
        print("\n正在检查每个重复组的字段差异...")
        
        sample_diffs = []  # 保存一些示例
        
        for idx, ((order_id, sub_orderid), group) in enumerate(grouped):
            if idx < 10:  # 保存前10个组作为示例
                group_diff = {
                    'Order ID': order_id,
                    'Sub orderid': sub_orderid,
                    'record_count': len(group),
                    'diff_fields': []
                }
            
            for col in check_columns:
                # 检查这个组内该字段是否有差异
                unique_values = group[col].nunique()
                
                if unique_values > 1:
                    field_diff_stats[col]['diff_groups'] += 1
                    if idx < 10:
                        group_diff['diff_fields'].append({
                            'field': col,
                            'unique_values': unique_values,
                            'values': group[col].unique().tolist()[:5]  # 最多显示5个不同值
                        })
                else:
                    field_diff_stats[col]['same_groups'] += 1
                
                field_diff_stats[col]['total_groups'] += 1
            
            if idx < 10:
                sample_diffs.append(group_diff)
            
            # 进度提示
            if (idx + 1) % 10000 == 0:
                print(f"  已处理 {idx + 1:,} / {total_groups:,} 个重复组...")
        
        # 计算每个字段的差异比例
        for col in check_columns:
            stats = field_diff_stats[col]
            if stats['total_groups'] > 0:
                stats['diff_percentage'] = (stats['diff_groups'] / stats['total_groups'] * 100)
        
        # 按差异组数排序
        sorted_fields = sorted(field_diff_stats.items(), 
                              key=lambda x: x[1]['diff_groups'], 
                              reverse=True)
        
        # 显示结果
        print("\n" + "="*80)
        print("【字段差异统计】")
        print("="*80)
        
        print(f"\n{'字段名':<40} {'有差异的组数':<15} {'差异比例':<15}")
        print("-"*70)
        
        # 只显示有差异的字段
        has_diff_fields = [(field, stats) for field, stats in sorted_fields if stats['diff_groups'] > 0]
        
        if has_diff_fields:
            for field, stats in has_diff_fields:
                print(f"{field:<40} {stats['diff_groups']:<15,} {stats['diff_percentage']:>14.2f}%")
        else:
            print("✅ 没有发现任何字段有差异！所有重复记录完全相同。")
        
        # 显示没有差异的字段
        no_diff_fields = [(field, stats) for field, stats in sorted_fields if stats['diff_groups'] == 0]
        
        if no_diff_fields:
            print(f"\n\n【完全相同的字段（无差异）】")
            print(f"共 {len(no_diff_fields)} 个字段在所有重复组中都相同:")
            for i, (field, stats) in enumerate(no_diff_fields[:20], 1):
                print(f"  {i}. {field}")
            if len(no_diff_fields) > 20:
                print(f"  ... 还有 {len(no_diff_fields) - 20} 个字段")
        
        # 显示示例
        if sample_diffs and has_diff_fields:
            print("\n" + "="*80)
            print("【重复记录差异示例 (前5组)】")
            print("="*80)
            
            for i, sample in enumerate(sample_diffs[:5], 1):
                print(f"\n示例 {i}:")
                print(f"  Order ID: {sample['Order ID']}")
                print(f"  Sub orderid: {sample['Sub orderid']}")
                print(f"  记录数: {sample['record_count']}")
                
                if sample['diff_fields']:
                    print(f"  有差异的字段:")
                    for diff in sample['diff_fields'][:5]:  # 最多显示5个差异字段
                        print(f"    - {diff['field']}: {diff['unique_values']} 个不同值")
                        print(f"      值: {diff['values']}")
                else:
                    print(f"  ✅ 所有字段都相同")
        
        # 保存详细报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"duplicate_diff_report_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("重复记录字段差异分析报告\n")
            f.write("="*80 + "\n\n")
            f.write(f"重复记录总数: {total_duplicate_records:,}\n")
            f.write(f"重复组数量: {total_groups:,}\n\n")
            f.write("【有差异的字段】\n")
            if has_diff_fields:
                for field, stats in has_diff_fields:
                    f.write(f"  {field}: {stats['diff_groups']:,} 组 ({stats['diff_percentage']:.2f}%)\n")
            else:
                f.write("  无差异字段\n")
            f.write("\n【无差异的字段】\n")
            f.write(f"  共 {len(no_diff_fields)} 个字段\n")
        
        print(f"\n报告已保存至: {report_file}")
        
        # 如果有差异，保存一些示例重复组的详细信息
        if has_diff_fields and len(sample_diffs) > 0:
            # 获取前几个重复组的完整记录
            sample_records = []
            for sample in sample_diffs[:5]:
                order_id = sample['Order ID']
                sub_orderid = sample['Sub orderid']
                records = duplicate_groups[(duplicate_groups['Order ID'] == order_id) & 
                                          (duplicate_groups['Sub orderid'] == sub_orderid)]
                sample_records.append(records)
            
            if sample_records:
                sample_df = pd.concat(sample_records)
                sample_file = self.output_dir / f"duplicate_diff_samples_{timestamp}.csv"
                sample_df.to_csv(sample_file, index=False, encoding='utf-8-sig')
                print(f"示例重复记录已保存至: {sample_file}")
        
        return {
            'total_duplicate_records': total_duplicate_records,
            'total_groups': total_groups,
            'fields_with_diff': len(has_diff_fields),
            'fields_no_diff': len(no_diff_fields),
            'field_diff_stats': field_diff_stats
        }


def main():
    """主函数"""
    try:
        # 创建分析器实例
        analyzer = DuplicateDiffAnalyzer()
        
        # 加载数据
        analyzer.load_data()
        
        # 分析重复记录的差异
        result = analyzer.analyze_duplicate_differences()
        
        print("\n" + "="*80)
        print("分析完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
