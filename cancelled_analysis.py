#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cancelled Rate 分析工具
功能：从订单数量和佣金收入两个维度分析 Cancelled Rate
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


class CancelledAnalyzer:
    """Cancelled Rate 分析器"""
    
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
    
    def analyze_cancelled_rate(self):
        """分析 Cancelled Rate（订单数量维度和佣金维度）"""
        print("\n" + "="*80)
        print("【Cancelled Rate 分析】")
        print("="*80)
        
        # 检查必要的列
        if 'Order Status' not in self.df.columns:
            print("错误: 找不到 'Order Status' 列")
            return None
        
        if 'Total agency commission' not in self.df.columns:
            print("错误: 找不到 'Total agency commission' 列")
            return None
        
        # 1. 按订单数量维度分析
        print("\n" + "="*80)
        print("【维度一：按订单数量计算 Cancelled Rate】")
        print("="*80)
        
        total_orders = len(self.df)
        status_counts = self.df['Order Status'].value_counts()
        
        print(f"\n订单状态分布:")
        print(f"{'状态':<20} {'订单数':<15} {'占比':<15}")
        print("-"*50)
        for status, count in status_counts.items():
            percentage = (count / total_orders * 100)
            print(f"{status:<20} {count:<15,} {percentage:>14.2f}%")
        
        # 计算 Cancelled Rate
        cancelled_orders = status_counts.get('Cancelled', 0)
        completed_orders = status_counts.get('Completed', 0)
        
        cancelled_rate_by_order = (cancelled_orders / total_orders * 100) if total_orders > 0 else 0
        
        print(f"\n【订单数量维度 - Cancelled Rate】")
        print(f"  总订单数: {total_orders:,}")
        print(f"  Cancelled 订单数: {cancelled_orders:,}")
        print(f"  Completed 订单数: {completed_orders:,}")
        print(f"  ➤ Cancelled Rate (订单维度): {cancelled_rate_by_order:.2f}%")
        
        # 2. 按佣金收入维度分析
        print("\n" + "="*80)
        print("【维度二：按佣金收入计算 Cancelled Rate】")
        print("="*80)
        
        # 按状态分组计算佣金总和
        commission_by_status = self.df.groupby('Order Status')['Total agency commission'].agg([
            ('订单数', 'count'),
            ('非空订单数', lambda x: x.notna().sum()),
            ('佣金总和', lambda x: x.sum()),
            ('佣金平均值', lambda x: x.mean())
        ]).round(2)
        
        print(f"\n各状态佣金统计:")
        print(commission_by_status.to_string())
        
        # 计算各状态的佣金总和
        total_commission = self.df['Total agency commission'].sum()
        
        # 获取各状态的佣金
        cancelled_commission = self.df[self.df['Order Status'] == 'Cancelled']['Total agency commission'].sum()
        completed_commission = self.df[self.df['Order Status'] == 'Completed']['Total agency commission'].sum()
        processing_commission = self.df[self.df['Order Status'] == 'Processing']['Total agency commission'].sum()
        
        # 计算佣金维度的 Cancelled Rate
        cancelled_rate_by_commission = (cancelled_commission / total_commission * 100) if total_commission > 0 else 0
        
        print(f"\n【佣金收入维度 - Cancelled Rate】")
        print(f"  总佣金收入: {total_commission:,.2f}")
        print(f"  Cancelled 订单佣金: {cancelled_commission:,.2f}")
        print(f"  Completed 订单佣金: {completed_commission:,.2f}")
        print(f"  Processing 订单佣金: {processing_commission:,.2f}")
        print(f"  ➤ Cancelled Rate (佣金维度): {cancelled_rate_by_commission:.2f}%")
        
        # 3. 对比两个维度
        print("\n" + "="*80)
        print("【两个维度对比】")
        print("="*80)
        
        print(f"\n按订单数量:")
        print(f"  Cancelled Rate: {cancelled_rate_by_order:.2f}%")
        print(f"  Cancelled 订单数: {cancelled_orders:,} / {total_orders:,}")
        
        print(f"\n按佣金收入:")
        print(f"  Cancelled Rate: {cancelled_rate_by_commission:.2f}%")
        print(f"  Cancelled 佣金: {cancelled_commission:,.2f} / {total_commission:,.2f}")
        
        # 计算差异
        rate_diff = cancelled_rate_by_commission - cancelled_rate_by_order
        print(f"\n差异分析:")
        if rate_diff > 0:
            print(f"  ⚠️  佣金维度的 Cancelled Rate 比订单维度高 {rate_diff:.2f} 个百分点")
            print(f"  → 说明：被取消的订单平均佣金较高")
        elif rate_diff < 0:
            print(f"  ✓  佣金维度的 Cancelled Rate 比订单维度低 {abs(rate_diff):.2f} 个百分点")
            print(f"  → 说明：被取消的订单平均佣金较低")
        else:
            print(f"  两个维度的 Cancelled Rate 相同")
        
        # 计算平均佣金
        avg_commission_all = total_commission / self.df['Total agency commission'].notna().sum()
        avg_commission_cancelled = cancelled_commission / self.df[self.df['Order Status'] == 'Cancelled']['Total agency commission'].notna().sum()
        avg_commission_completed = completed_commission / self.df[self.df['Order Status'] == 'Completed']['Total agency commission'].notna().sum()
        
        print(f"\n平均佣金对比:")
        print(f"  所有订单平均佣金: {avg_commission_all:,.2f}")
        print(f"  Cancelled 订单平均佣金: {avg_commission_cancelled:,.2f}")
        print(f"  Completed 订单平均佣金: {avg_commission_completed:,.2f}")
        
        # 保存报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"cancelled_rate_report_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("Cancelled Rate 分析报告\n")
            f.write("="*80 + "\n\n")
            f.write("【维度一：按订单数量】\n")
            f.write(f"  总订单数: {total_orders:,}\n")
            f.write(f"  Cancelled 订单数: {cancelled_orders:,}\n")
            f.write(f"  Cancelled Rate: {cancelled_rate_by_order:.2f}%\n\n")
            f.write("【维度二：按佣金收入】\n")
            f.write(f"  总佣金收入: {total_commission:,.2f}\n")
            f.write(f"  Cancelled 订单佣金: {cancelled_commission:,.2f}\n")
            f.write(f"  Cancelled Rate: {cancelled_rate_by_commission:.2f}%\n\n")
            f.write("【对比】\n")
            f.write(f"  差异: {rate_diff:.2f} 个百分点\n")
            f.write(f"  所有订单平均佣金: {avg_commission_all:,.2f}\n")
            f.write(f"  Cancelled 订单平均佣金: {avg_commission_cancelled:,.2f}\n")
            f.write(f"  Completed 订单平均佣金: {avg_commission_completed:,.2f}\n")
        
        print(f"\n报告已保存至: {report_file}")
        
        return {
            'cancelled_rate_by_order': cancelled_rate_by_order,
            'cancelled_rate_by_commission': cancelled_rate_by_commission,
            'total_orders': total_orders,
            'cancelled_orders': cancelled_orders,
            'total_commission': total_commission,
            'cancelled_commission': cancelled_commission,
            'avg_commission_all': avg_commission_all,
            'avg_commission_cancelled': avg_commission_cancelled,
            'avg_commission_completed': avg_commission_completed
        }


def main():
    """主函数"""
    try:
        # 创建分析器实例
        analyzer = CancelledAnalyzer()
        
        # 加载数据
        analyzer.load_data()
        
        # 分析 Cancelled Rate
        result = analyzer.analyze_cancelled_rate()
        
        print("\n" + "="*80)
        print("分析完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

