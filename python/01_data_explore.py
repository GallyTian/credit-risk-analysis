"""
信贷风险分析 - 数据探索性分析 (EDA)
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置输出目录
output_dir = Path(r'D:\Projects\credit-risk-analysis\output')
output_dir.mkdir(parents=True, exist_ok=True)

# 1. 加载数据
print("=" * 60) 
print("1. 加载数据")
print("=" * 60)
data_path = Path(r'D:\Projects\credit-risk-analysis\data\raw\loan_data_2023_2025.csv')
df = pd.read_csv(data_path)
print(f"数据形状: {df.shape}")
print(f"\n前5行数据:")
print(df.head())

# 2. 数据概览
print("\n" + "=" * 60)
print("2. 数据概览")
print("=" * 60)
print(f"\n数据类型:")
print(df.dtypes)
print(f"\n缺失值统计:")
print(df.isnull().sum())
print(f"\n描述性统计:")
print(df.describe())

# 3. 目标变量分析
print("\n" + "=" * 60)
print("3. 目标变量分析")
print("=" * 60)
df['is_default'] = (df['loan_status'] == 'Charged Off').astype(int)
default_rate = df['is_default'].mean()
print(f"违约率: {default_rate:.2%}")
print(f"正常样本: {(df['is_default'] == 0).sum()}")
print(f"违约样本: {(df['is_default'] == 1).sum()}")

# 4. 各特征与违约关系分析
print("\n" + "=" * 60)
print("4. 特征分析")
print("=" * 60)

# 4.1 信用等级分析
grade_analysis = df.groupby('grade').agg({
    'is_default': ['count', 'sum', 'mean'],
    'loan_amount': 'mean',
    'interest_rate': 'mean'
}).round(4)
grade_analysis.columns = ['总样本数', '违约数', '违约率', '平均贷款金额', '平均利率']
print("\n信用等级分析:")
print(grade_analysis)

# 4.2 收入分段分析
df['income_segment'] = pd.cut(df['annual_income'], 
                               bins=[0, 50000, 100000, float('inf')],
                               labels=['低 (<50K)', '中 (50K-100K)', '高 (>=100K)'])
income_analysis = df.groupby('income_segment').agg({
    'is_default': ['count', 'sum', 'mean']
}).round(4)
income_analysis.columns = ['总样本数', '违约数', '违约率']
print("\n收入分段分析:")
print(income_analysis)

# 4.3 DTI 分段分析
df['dti_segment'] = pd.cut(df['dti'], 
                            bins=[0, 10, 20, 30, float('inf')],
                            labels=['低 (<10%)', '中低 (10-20%)', '中高 (20-30%)', '高 (>=30%)'])
dti_analysis = df.groupby('dti_segment').agg({
    'is_default': ['count', 'sum', 'mean']
}).round(4)
dti_analysis.columns = ['总样本数', '违约数', '违约率']
print("\nDTI 分段分析:")
print(dti_analysis)

# 4.4 逾期记录分析
df['delinquency_group'] = df['delinquency_2years'].apply(
    lambda x: '无逾期' if x == 0 else ('1次逾期' if x == 1 else ('2次逾期' if x == 2 else '多次逾期'))
)
delinq_analysis = df.groupby('delinquency_group').agg({
    'is_default': ['count', 'sum', 'mean']
}).round(4)
delinq_analysis.columns = ['总样本数', '违约数', '违约率']
print("\n逾期记录分析:")
print(delinq_analysis)

# 5. 可视化
print("\n" + "=" * 60)
print("5. 生成可视化图表")
print("=" * 60)

# 5.1 信用等级违约率
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 信用等级违约率
grade_default = df.groupby('grade')['is_default'].mean().reset_index()
axes[0, 0].bar(grade_default['grade'], grade_default['is_default'], color='steelblue')
axes[0, 0].set_title('信用等级 vs 违约率')
axes[0, 0].set_xlabel('信用等级')
axes[0, 0].set_ylabel('违约率')
axes[0, 0].grid(axis='y', alpha=0.3)

# 收入分段违约率
income_default = df.groupby('income_segment')['is_default'].mean().reset_index()
axes[0, 1].bar(income_default['income_segment'], income_default['is_default'], color='coral')
axes[0, 1].set_title('收入分段 vs 违约率')
axes[0, 1].set_xlabel('收入分段')
axes[0, 1].set_ylabel('违约率')
axes[0, 1].grid(axis='y', alpha=0.3)

# DTI 违约率
dti_default = df.groupby('dti_segment')['is_default'].mean().reset_index()
axes[1, 0].bar(dti_default['dti_segment'], dti_default['is_default'], color='forestgreen')
axes[1, 0].set_title('DTI（债务收入比） vs 违约率')
axes[1, 0].set_xlabel('DTI 分段')
axes[1, 0].set_ylabel('违约率')
axes[1, 0].grid(axis='y', alpha=0.3)

# 逾期记录违约率
delinq_default = df.groupby('delinquency_group')['is_default'].mean().reset_index()
axes[1, 1].bar(delinq_default['delinquency_group'], delinq_default['is_default'], color='purple')
axes[1, 1].set_title('逾期记录 vs 违约率')
axes[1, 1].set_xlabel('逾期次数')
axes[1, 1].set_ylabel('违约率')
axes[1, 1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / 'feature_analysis.png', dpi=150, bbox_inches='tight')
print("✓ 已保存: feature_analysis.png")

# 5.2 时间趋势
df['issue_date'] = pd.to_datetime(df['issue_date'])
df['year_month'] = df['issue_date'].dt.to_period('M')
monthly_trend = df.groupby('year_month')['is_default'].mean().reset_index()
monthly_trend['year_month'] = monthly_trend['year_month'].astype(str)

fig, ax = plt.subplots(figsize=(12, 6))
ax.plot(monthly_trend['year_month'], monthly_trend['is_default'], marker='o', linewidth=2, markersize=4)
ax.set_title('月度违约率趋势 (2023-2025)')
ax.set_xlabel('年月')
ax.set_ylabel('违约率')
ax.grid(alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(output_dir / 'monthly_trend.png', dpi=150, bbox_inches='tight')
print("✓ 已保存: monthly_trend.png")

# 5.3 相关性热力图
numeric_cols = ['loan_amount', 'interest_rate', 'annual_income', 'employment_length', 
                'dti', 'delinquency_2years', 'inquiries_6months', 'open_accounts', 
                'total_accounts', 'is_default']
corr_matrix = df[numeric_cols].corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0, ax=ax)
ax.set_title('特征相关性热力图')
plt.tight_layout()
plt.savefig(output_dir / 'correlation_heatmap.png', dpi=150, bbox_inches='tight')
print("✓ 已保存: correlation_heatmap.png")

# 6. 保存分析结果
print("\n" + "=" * 60)
print("6. 保存分析结果")
print("=" * 60)

# 保存各分析结果到 CSV
grade_analysis.to_csv(output_dir / 'grade_analysis.csv', encoding='utf-8-sig')
income_analysis.to_csv(output_dir / 'income_analysis.csv', encoding='utf-8-sig')
dti_analysis.to_csv(output_dir / 'dti_analysis.csv', encoding='utf-8-sig')
delinq_analysis.to_csv(output_dir / 'delinquency_analysis.csv', encoding='utf-8-sig')
monthly_trend.to_csv(output_dir / 'monthly_trend.csv', index=False, encoding='utf-8-sig')

print("✓ 分析结果已保存到 output/ 目录")

print("\n" + "=" * 60)
print("EDA 分析完成!")
print("=" * 60)
