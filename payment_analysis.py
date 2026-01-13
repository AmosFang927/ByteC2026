#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
付款率分析工具
功能：分析付款率和未付款佣金比例
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


class PaymentAnalyzer:
    """付款率分析器"""
    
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
    
    def analyze_payment_rate(self):
        """分析付款率和未付款佣金比例"""
        print("\n" + "="*80)
        print("【付款率分析】")
        print("="*80)
        
        # 检查必要的列
        if 'Payment account' not in self.df.columns:
            print("错误: 找不到 'Payment account' 列")
            return None
        
        if 'Total agency commission' not in self.df.columns:
            print("错误: 找不到 'Total agency commission' 列")
            return None
        
        # 基本统计
        total_orders = len(self.df)
        
        # 1. 分析 Payment account 字段
        print("\n【Payment account 字段分析】")
        
        # 识别未付款订单（Payment account 为 "/"）
        unpaid_orders = self.df[self.df['Payment account'] == '/']
        paid_orders = self.df[self.df['Payment account'] != '/']
        
        unpaid_count = len(unpaid_orders)
        paid_count = len(paid_orders)
        
        # 计算付款率
        payment_rate = (paid_count / total_orders * 100) if total_orders > 0 else 0
        unpaid_rate = (unpaid_count / total_orders * 100) if total_orders > 0 else 0
        
        print(f"\n【订单数量维度】")
        print(f"  总订单数: {total_orders:,}")
        print(f"  已付款订单数 (Payment account ≠ '/'): {paid_count:,}")
        print(f"  未付款订单数 (Payment account = '/'): {unpaid_count:,}")
        print(f"\n  ➤ 付款率: {payment_rate:.2f}%")
        print(f"  ➤ 未付款率: {unpaid_rate:.2f}%")
        
        # 2. 分析 Total Agency Commission
        print("\n" + "="*80)
        print("【未付款佣金分析】")
        print("="*80)
        
        # 总佣金
        total_commission = self.df['Total agency commission'].sum()
        total_commission_count = self.df['Total agency commission'].notna().sum()
        
        # 未付款订单的佣金
        unpaid_commission = unpaid_orders['Total agency commission'].sum()
        unpaid_commission_count = unpaid_orders['Total agency commission'].notna().sum()
        unpaid_commission_null = unpaid_orders['Total agency commission'].isna().sum()
        
        # 已付款订单的佣金
        paid_commission = paid_orders['Total agency commission'].sum()
        paid_commission_count = paid_orders['Total agency commission'].notna().sum()
        
        # 计算未付款佣金比例
        unpaid_commission_rate = (unpaid_commission / total_commission * 100) if total_commission > 0 else 0
        paid_commission_rate = (paid_commission / total_commission * 100) if total_commission > 0 else 0
        
        print(f"\n【佣金收入维度】")
        print(f"  总佣金 (Total Agency Commission): {total_commission:,.2f}")
        print(f"  - 非空记录数: {total_commission_count:,}")
        
        print(f"\n  已付款订单佣金: {paid_commission:,.2f}")
        print(f"  - 订单数: {paid_count:,}")
        print(f"  - 非空记录数: {paid_commission_count:,}")
        print(f"  - 占总佣金比例: {paid_commission_rate:.2f}%")
        
        print(f"\n  未付款订单佣金 (Payment account = '/'): {unpaid_commission:,.2f}")
        print(f"  - 订单数: {unpaid_count:,}")
        print(f"  - 非空记录数: {unpaid_commission_count:,}")
        print(f"  - 空值记录数: {unpaid_commission_null:,}")
        print(f"  - 占总佣金比例: {unpaid_commission_rate:.2f}%")
        
        print(f"\n  ➤ 未付款佣金比例: {unpaid_commission_rate:.2f}%")
        print(f"  ➤ 未付款佣金金额: {unpaid_commission:,.2f}")
        
        # 3. 平均佣金对比
        avg_commission_all = total_commission / total_commission_count if total_commission_count > 0 else 0
        avg_commission_paid = paid_commission / paid_commission_count if paid_commission_count > 0 else 0
        avg_commission_unpaid = unpaid_commission / unpaid_commission_count if unpaid_commission_count > 0 else 0
        
        print(f"\n【平均佣金对比】")
        print(f"  所有订单平均佣金: {avg_commission_all:,.2f}")
        print(f"  已付款订单平均佣金: {avg_commission_paid:,.2f}")
        print(f"  未付款订单平均佣金: {avg_commission_unpaid:,.2f}")
        
        # 4. 查看未付款订单的状态分布
        print(f"\n【未付款订单的 Order Status 分布】")
        unpaid_status = unpaid_orders['Order Status'].value_counts()
        print(f"{'状态':<20} {'订单数':<15} {'占未付款订单比例':<20}")
        print("-"*55)
        for status, count in unpaid_status.items():
            percentage = (count / unpaid_count * 100) if unpaid_count > 0 else 0
            print(f"{status:<20} {count:<15,} {percentage:>19.2f}%")
        
        # 5. 查看 Payment account 的值分布（显示前20）
        print(f"\n【Payment account 值分布 (Top 20)】")
        payment_account_counts = self.df['Payment account'].value_counts().head(20)
        print(f"{'Payment account':<40} {'订单数':<15} {'占比':<15}")
        print("-"*70)
        for value, count in payment_account_counts.items():
            percentage = (count / total_orders * 100)
            value_str = str(value)[:38]
            print(f"{value_str:<40} {count:<15,} {percentage:>14.2f}%")
        
        # 保存详细报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"payment_rate_report_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("付款率分析报告\n")
            f.write("="*80 + "\n\n")
            f.write("【订单数量维度】\n")
            f.write(f"  总订单数: {total_orders:,}\n")
            f.write(f"  已付款订单数: {paid_count:,}\n")
            f.write(f"  未付款订单数: {unpaid_count:,}\n")
            f.write(f"  付款率: {payment_rate:.2f}%\n")
            f.write(f"  未付款率: {unpaid_rate:.2f}%\n\n")
            f.write("【佣金收入维度】\n")
            f.write(f"  总佣金: {total_commission:,.2f}\n")
            f.write(f"  已付款订单佣金: {paid_commission:,.2f} ({paid_commission_rate:.2f}%)\n")
            f.write(f"  未付款订单佣金: {unpaid_commission:,.2f} ({unpaid_commission_rate:.2f}%)\n\n")
            f.write("【平均佣金】\n")
            f.write(f"  所有订单: {avg_commission_all:,.2f}\n")
            f.write(f"  已付款订单: {avg_commission_paid:,.2f}\n")
            f.write(f"  未付款订单: {avg_commission_unpaid:,.2f}\n\n")
            f.write("【未付款订单状态分布】\n")
            for status, count in unpaid_status.items():
                percentage = (count / unpaid_count * 100) if unpaid_count > 0 else 0
                f.write(f"  {status}: {count:,} ({percentage:.2f}%)\n")
        
        print(f"\n报告已保存至: {report_file}")
        
        # 保存未付款订单明细
        unpaid_file = self.output_dir / f"unpaid_orders_{timestamp}.csv"
        unpaid_orders.to_csv(unpaid_file, index=False, encoding='utf-8-sig')
        print(f"未付款订单明细已保存至: {unpaid_file}")
        
        return {
            'total_orders': total_orders,
            'paid_count': paid_count,
            'unpaid_count': unpaid_count,
            'payment_rate': payment_rate,
            'unpaid_rate': unpaid_rate,
            'total_commission': total_commission,
            'paid_commission': paid_commission,
            'unpaid_commission': unpaid_commission,
            'unpaid_commission_rate': unpaid_commission_rate,
            'avg_commission_all': avg_commission_all,
            'avg_commission_paid': avg_commission_paid,
            'avg_commission_unpaid': avg_commission_unpaid
        }


def main():
    """主函数"""
    try:
        # 创建分析器实例
        analyzer = PaymentAnalyzer()
        
        # 加载数据
        analyzer.load_data()
        
        # 分析付款率
        result = analyzer.analyze_payment_rate()
        
        print("\n" + "="*80)
        print("分析完成！")
        print("="*80)
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

