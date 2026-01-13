#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据去重分析工具
功能：分析重复数据并计算去重后的统计值
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


class DedupAnalyzer:
    """去重分析器"""
    
    def __init__(self, input_file="Output/merged_data.csv", output_dir="Output"):
        self.input_file = Path(input_file)
        self.output_dir = Path(output_dir)
        self.df = None
        
    def load_data(self):
        """加载合并后的数据"""
        print("加载数据中...")
        self.df = pd.read_csv(self.input_file)
        print(f"数据加载完成: {len(self.df):,} 行")
        return self.df
    
    def analyze_duplicates(self):
        """分析 Order ID + Product ID 的重复情况"""
        print("\n" + "="*80)
        print("【重复数据分析】")
        print("="*80)
        
        # 检查列是否存在
        if 'Order ID' not in self.df.columns or 'Product ID' not in self.df.columns:
            print("错误: 找不到 'Order ID' 或 'Product ID' 列")
            return None
        
        # 统计原始数据
        total_rows = len(self.df)
        print(f"\n原始数据总行数: {total_rows:,}")
        
        # 基于 Order ID + Product ID 识别重复
        duplicate_key = ['Order ID', 'Product ID']
        
        # 标记重复
        self.df['is_duplicate'] = self.df.duplicated(subset=duplicate_key, keep='first')
        
        # 统计重复情况
        duplicate_count = self.df['is_duplicate'].sum()
        unique_count = total_rows - duplicate_count
        
        print(f"\n去重后保留行数: {unique_count:,}")
        print(f"重复行数: {duplicate_count:,}")
        print(f"重复率: {(duplicate_count/total_rows*100):.2f}%")
        
        # 统计重复组
        dup_groups = self.df.groupby(duplicate_key).size()
        dup_groups_with_duplicates = dup_groups[dup_groups > 1]
        
        print(f"\n重复组数量: {len(dup_groups_with_duplicates):,}")
        print(f"唯一组数量: {len(dup_groups):,}")
        
        # 显示重复最多的组（前20）
        if len(dup_groups_with_duplicates) > 0:
            print(f"\n重复次数最多的组 (Top 20):")
            print(f"{'Order ID':<20} {'Product ID':<20} {'重复次数':<15}")
            print("-"*55)
            top_duplicates = dup_groups_with_duplicates.sort_values(ascending=False).head(20)
            for (order_id, product_id), count in top_duplicates.items():
                print(f"{str(order_id):<20} {str(product_id):<20} {count:<15,}")
        
        return {
            'total_rows': total_rows,
            'unique_rows': unique_count,
            'duplicate_rows': duplicate_count,
            'duplicate_groups': len(dup_groups_with_duplicates),
            'unique_groups': len(dup_groups)
        }
    
    def calculate_estimated_commission(self):
        """计算去重后的 Estimated commission base 总值"""
        print("\n" + "="*80)
        print("【Estimated commission base 分析】")
        print("="*80)
        
        # 检查列是否存在
        if 'Estimated commission base' not in self.df.columns:
            print("错误: 找不到 'Estimated commission base' 列")
            return None
        
        # 原始数据的总值
        original_total = self.df['Estimated commission base'].sum()
        original_count = self.df['Estimated commission base'].notna().sum()
        original_null = self.df['Estimated commission base'].isna().sum()
        
        print(f"\n【原始数据（包含重复）】")
        print(f"总行数: {len(self.df):,}")
        print(f"非空行数: {original_count:,}")
        print(f"空值行数: {original_null:,}")
        print(f"Estimated commission base 总值: {original_total:,.2f}")
        if original_count > 0:
            print(f"平均值: {original_total/original_count:,.2f}")
        
        # 去重后的数据
        df_deduped = self.df[~self.df['is_duplicate']].copy()
        
        deduped_total = df_deduped['Estimated commission base'].sum()
        deduped_count = df_deduped['Estimated commission base'].notna().sum()
        deduped_null = df_deduped['Estimated commission base'].isna().sum()
        
        print(f"\n【去重后数据（Order ID + Product ID 唯一）】")
        print(f"总行数: {len(df_deduped):,}")
        print(f"非空行数: {deduped_count:,}")
        print(f"空值行数: {deduped_null:,}")
        print(f"Estimated commission base 总值: {deduped_total:,.2f}")
        if deduped_count > 0:
            print(f"平均值: {deduped_total/deduped_count:,.2f}")
        
        # 差异
        diff_total = original_total - deduped_total
        diff_rows = len(self.df) - len(df_deduped)
        
        print(f"\n【差异】")
        print(f"减少的行数: {diff_rows:,}")
        print(f"减少的总值: {diff_total:,.2f}")
        print(f"差异占比: {(diff_total/original_total*100):.2f}%")
        
        # 保存去重后的数据
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.output_dir / f"deduplicated_data_{timestamp}.csv"
        df_deduped.drop(columns=['is_duplicate'], inplace=True)
        df_deduped.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n去重后的数据已保存至: {output_file}")
        
        # 保存详细报告
        report_file = self.output_dir / f"dedup_report_{timestamp}.txt"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("数据去重分析报告\n")
            f.write("="*80 + "\n\n")
            f.write(f"原始数据总行数: {len(self.df):,}\n")
            f.write(f"去重后保留行数: {len(df_deduped):,}\n")
            f.write(f"重复行数: {diff_rows:,}\n\n")
            f.write(f"【Estimated commission base】\n")
            f.write(f"原始总值: {original_total:,.2f}\n")
            f.write(f"去重后总值: {deduped_total:,.2f}\n")
            f.write(f"差异: {diff_total:,.2f}\n")
        print(f"详细报告已保存至: {report_file}")
        
        return {
            'original_total': original_total,
            'deduped_total': deduped_total,
            'difference': diff_total,
            'original_rows': len(self.df),
            'deduped_rows': len(df_deduped),
            'output_file': output_file
        }
    
    def generate_summary(self):
        """生成总结报告"""
        print("\n" + "="*80)
        print("【总结】")
        print("="*80)
        
        print("\n✅ 所有分析完成！")
        print(f"\n生成的文件:")
        print(f"  1. 去重后的数据文件（CSV格式）")
        print(f"  2. 详细分析报告（TXT格式）")
        print(f"\n文件保存位置: {self.output_dir.absolute()}/")


def main():
    """主函数"""
    try:
        # 创建分析器实例
        analyzer = DedupAnalyzer()
        
        # 加载数据
        analyzer.load_data()
        
        # 分析重复情况
        analyzer.analyze_duplicates()
        
        # 计算去重后的 Estimated commission base
        analyzer.calculate_estimated_commission()
        
        # 生成总结
        analyzer.generate_summary()
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

