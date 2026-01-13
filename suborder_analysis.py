#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sub orderid 重复分析工具
功能：分析 Order ID + Sub orderid 的重复情况
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


class SubOrderAnalyzer:
    """Sub orderid 分析器"""
    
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
    
    def analyze_suborder_duplicates(self):
        """分析 Order ID + Sub orderid 的重复情况"""
        print("\n" + "="*80)
        print("【Order ID + Sub orderid 重复分析】")
        print("="*80)
        
        # 检查必要的列
        if 'Order ID' not in self.df.columns:
            print("错误: 找不到 'Order ID' 列")
            return None
        
        if 'Sub orderid' not in self.df.columns:
            print("错误: 找不到 'Sub orderid' 列")
            return None
        
        # 统计原始数据
        total_rows = len(self.df)
        print(f"\n原始数据总行数: {total_rows:,}")
        
        # 1. 分析 Order ID + Sub orderid 重复
        duplicate_key = ['Order ID', 'Sub orderid']
        
        # 标记重复
        self.df['is_duplicate_suborder'] = self.df.duplicated(subset=duplicate_key, keep='first')
        
        # 统计重复情况
        duplicate_count = self.df['is_duplicate_suborder'].sum()
        unique_count = total_rows - duplicate_count
        
        print(f"\n【基于 Order ID + Sub orderid 去重】")
        print(f"  去重后保留行数: {unique_count:,}")
        print(f"  重复行数: {duplicate_count:,}")
        print(f"  重复率: {(duplicate_count/total_rows*100):.2f}%")
        
        # 统计重复组
        dup_groups = self.df.groupby(duplicate_key).size()
        dup_groups_with_duplicates = dup_groups[dup_groups > 1]
        
        print(f"\n  重复组数量: {len(dup_groups_with_duplicates):,}")
        print(f"  唯一组数量: {len(dup_groups):,}")
        
        # 显示重复最多的组（前20）
        if len(dup_groups_with_duplicates) > 0:
            print(f"\n【重复次数最多的组 (Top 20)】")
            print(f"{'Order ID':<25} {'Sub orderid':<25} {'重复次数':<15}")
            print("-"*65)
            top_duplicates = dup_groups_with_duplicates.sort_values(ascending=False).head(20)
            for (order_id, sub_orderid), count in top_duplicates.items():
                print(f"{str(order_id):<25} {str(sub_orderid):<25} {count:<15,}")
        else:
            print("\n✅ 没有发现 Order ID + Sub orderid 相同的重复记录！")
        
        # 2. 对比：Order ID + Product ID 的重复情况
        print("\n" + "="*80)
        print("【对比：Order ID + Product ID 重复分析】")
        print("="*80)
        
        if 'Product ID' in self.df.columns:
            duplicate_key_product = ['Order ID', 'Product ID']
            self.df['is_duplicate_product'] = self.df.duplicated(subset=duplicate_key_product, keep='first')
            
            duplicate_count_product = self.df['is_duplicate_product'].sum()
            unique_count_product = total_rows - duplicate_count_product
            
            print(f"\n【基于 Order ID + Product ID 去重】")
            print(f"  去重后保留行数: {unique_count_product:,}")
            print(f"  重复行数: {duplicate_count_product:,}")
            print(f"  重复率: {(duplicate_count_product/total_rows*100):.2f}%")
            
            # 统计重复组
            dup_groups_product = self.df.groupby(duplicate_key_product).size()
            dup_groups_with_duplicates_product = dup_groups_product[dup_groups_product > 1]
            
            print(f"\n  重复组数量: {len(dup_groups_with_duplicates_product):,}")
            print(f"  唯一组数量: {len(dup_groups_product):,}")
        
        # 3. 对比两种去重方式
        print("\n" + "="*80)
        print("【两种去重方式对比】")
        print("="*80)
        
        print(f"\n{'去重方式':<30} {'去重后行数':<20} {'重复行数':<15} {'重复率':<15}")
        print("-"*80)
        print(f"{'Order ID + Sub orderid':<30} {unique_count:<20,} {duplicate_count:<15,} {(duplicate_count/total_rows*100):>14.2f}%")
        if 'Product ID' in self.df.columns:
            print(f"{'Order ID + Product ID':<30} {unique_count_product:<20,} {duplicate_count_product:<15,} {(duplicate_count_product/total_rows*100):>14.2f}%")
        
        # 4. 检查 Sub orderid 的值分布
        print("\n" + "="*80)
        print("【Sub orderid 字段分析】")
        print("="*80)
        
        sub_orderid_null = self.df['Sub orderid'].isna().sum()
        sub_orderid_notnull = self.df['Sub orderid'].notna().sum()
        sub_orderid_unique = self.df['Sub orderid'].nunique()
        
        print(f"\n  总记录数: {total_rows:,}")
        print(f"  非空记录数: {sub_orderid_notnull:,}")
        print(f"  空值记录数: {sub_orderid_null:,}")
        print(f"  唯一值数量: {sub_orderid_unique:,}")
        
        # 显示 Sub orderid 值分布（前20）
        if sub_orderid_notnull > 0:
            print(f"\n【Sub orderid 值分布 (Top 20)】")
            sub_orderid_counts = self.df['Sub orderid'].value_counts().head(20)
            print(f"{'Sub orderid':<40} {'出现次数':<15} {'占比':<15}")
            print("-"*70)
            for value, count in sub_orderid_counts.items():
                percentage = (count / total_rows * 100)
                value_str = str(value)[:38]
                print(f"{value_str:<40} {count:<15,} {percentage:>14.2f}%")
        
        # 5. 查看同时满足两种重复的记录
        print("\n" + "="*80)
        print("【同时满足两种重复条件的记录】")
        print("="*80)
        
        if 'Product ID' in self.df.columns:
            both_duplicate = self.df[(self.df['is_duplicate_suborder']) & (self.df['is_duplicate_product'])]
            print(f"\n  同时重复的记录数: {len(both_duplicate):,}")
            print(f"  占总记录数比例: {(len(both_duplicate)/total_rows*100):.2f}%")
        
        # 保存报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"suborder_analysis_report_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("Order ID + Sub orderid 重复分析报告\n")
            f.write("="*80 + "\n\n")
            f.write(f"原始数据总行数: {total_rows:,}\n\n")
            f.write("【Order ID + Sub orderid 去重】\n")
            f.write(f"  去重后保留行数: {unique_count:,}\n")
            f.write(f"  重复行数: {duplicate_count:,}\n")
            f.write(f"  重复率: {(duplicate_count/total_rows*100):.2f}%\n")
            f.write(f"  重复组数量: {len(dup_groups_with_duplicates):,}\n\n")
            if 'Product ID' in self.df.columns:
                f.write("【Order ID + Product ID 去重】\n")
                f.write(f"  去重后保留行数: {unique_count_product:,}\n")
                f.write(f"  重复行数: {duplicate_count_product:,}\n")
                f.write(f"  重复率: {(duplicate_count_product/total_rows*100):.2f}%\n")
                f.write(f"  重复组数量: {len(dup_groups_with_duplicates_product):,}\n\n")
            f.write("【Sub orderid 字段】\n")
            f.write(f"  非空记录数: {sub_orderid_notnull:,}\n")
            f.write(f"  空值记录数: {sub_orderid_null:,}\n")
            f.write(f"  唯一值数量: {sub_orderid_unique:,}\n")
        
        print(f"\n报告已保存至: {report_file}")
        
        # 如果有重复，保存重复记录明细
        if duplicate_count > 0:
            duplicate_records = self.df[self.df['is_duplicate_suborder']]
            duplicate_file = self.output_dir / f"suborder_duplicates_{timestamp}.csv"
            duplicate_records.to_csv(duplicate_file, index=False, encoding='utf-8-sig')
            print(f"重复记录明细已保存至: {duplicate_file}")
        
        return {
            'total_rows': total_rows,
            'unique_count_suborder': unique_count,
            'duplicate_count_suborder': duplicate_count,
            'duplicate_groups_suborder': len(dup_groups_with_duplicates),
            'unique_count_product': unique_count_product if 'Product ID' in self.df.columns else None,
            'duplicate_count_product': duplicate_count_product if 'Product ID' in self.df.columns else None
        }


def main():
    """主函数"""
    try:
        # 创建分析器实例
        analyzer = SubOrderAnalyzer()
        
        # 加载数据
        analyzer.load_data()
        
        # 分析 Sub orderid 重复情况
        result = analyzer.analyze_suborder_duplicates()
        
        print("\n" + "="*80)
        print("分析完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
