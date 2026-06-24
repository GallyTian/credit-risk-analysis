"""
信贷风险分析 - 特征工程
"""
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import LabelEncoder

# 设置路径
data_dir = Path(r'D:\Projects\credit-risk-analysis\data')
output_dir = Path(r'D:\Projects\credit-risk-analysis\output')

# 1. 加载数据
print("=" * 60)
print("1. 加载数据")
print("=" * 60)
df = pd.read_csv(data_dir / 'raw' / 'loan_data_2023_2025.csv')
print(f"原始数据形状: {df.shape}")

# 2. 数据预处理
print("\n" + "=" * 60)
print("2. 数据预处理")
print("=" * 60)

# 2.1 创建目标变量
df['is_default'] = (df['loan_status'] == 'Charged Off').astype(int)
print(f"目标变量创建完成，违约率: {df['is_default'].mean():.2%}")

# 2.2 日期处理
df['issue_date'] = pd.to_datetime(df['issue_date'])
df['issue_year'] = df['issue_date'].dt.year
df['issue_month'] = df['issue_date'].dt.month

# 2.3 处理缺失值（如果有的话）
print(f"\n缺失值统计:")
print(df.isnull().sum()[df.isnull().sum() > 0])

# 3. 特征工程
print("\n" + "=" * 60)
print("3. 特征工程")
print("=" * 60)

# 3.1 衍生特征
print("\n创建衍生特征...")

# 收入负债比
df['loan_to_income'] = df['loan_amount'] / df['annual_income']

# 账户使用率
df['account_utilization'] = df['open_accounts'] / df['total_accounts']

# 收入分段
df['income_segment'] = pd.cut(df['annual_income'], 
                               bins=[0, 50000, 100000, float('inf')],
                               labels=[0, 1, 2])  # 0=低, 1=中, 2=高

# DTI 分段
df['dti_segment'] = pd.cut(df['dti'], 
                            bins=[0, 10, 20, 30, float('inf')],
                            labels=[0, 1, 2, 3])  # 0=低, 1=中低, 2=中高, 3=高

# 逾期记录分组
df['delinquency_group'] = df['delinquency_2years'].apply(
    lambda x: 0 if x == 0 else (1 if x == 1 else (2 if x == 2 else 3))
)

# 信用等级编码
grade_map = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4, 'F': 5, 'G': 6}
df['grade_encoded'] = df['grade'].map(grade_map)

# 住房情况编码
home_map = {'OWN': 0, 'MORTGAGE': 1, 'RENT': 2, 'OTHER': 3}
df['home_encoded'] = df['home_ownership'].map(home_map)

# 3.2 分箱处理（用于评分卡）
print("\n创建分箱特征...")

# 贷款金额分箱
df['loan_amount_bin'] = pd.cut(df['loan_amount'], 
                                bins=[0, 10000, 20000, 30000, float('inf')],
                                labels=[0, 1, 2, 3])

# 利率分箱
df['interest_rate_bin'] = pd.cut(df['interest_rate'],
                                  bins=[0, 10, 15, 20, float('inf')],
                                  labels=[0, 1, 2, 3])

# 工作年限分箱
df['employment_length_bin'] = pd.cut(df['employment_length'],
                                      bins=[-1, 2, 5, 10, float('inf')],
                                      labels=[0, 1, 2, 3])

# 3.3 查看衍生特征
print("\n衍生特征列表:")
derived_features = [
    'loan_to_income', 'account_utilization', 'income_segment', 
    'dti_segment', 'delinquency_group', 'grade_encoded', 'home_encoded',
    'loan_amount_bin', 'interest_rate_bin', 'employment_length_bin'
]
for feat in derived_features:
    print(f"  - {feat}: {df[feat].nunique()} 个唯一值")

# 4. 特征选择
print("\n" + "=" * 60)
print("4. 特征选择")
print("=" * 60)

# 选择用于建模的特征
feature_cols = [
    # 原始特征
    'loan_amount', 'term', 'interest_rate', 'grade_encoded',
    'annual_income', 'employment_length', 'home_encoded', 'dti',
    'delinquency_2years', 'inquiries_6months', 'open_accounts', 'total_accounts',
    # 衍生特征
    'loan_to_income', 'account_utilization', 'income_segment',
    'dti_segment', 'delinquency_group', 'grade_encoded'
]

# 去重
feature_cols = list(set(feature_cols))
print(f"\n选择 {len(feature_cols)} 个特征用于建模:")
for i, feat in enumerate(feature_cols, 1):
    print(f"  {i}. {feat}")

# 5. 保存处理后的数据
print("\n" + "=" * 60)
print("5. 保存处理后的数据")
print("=" * 60)

# 保存完整数据
df_processed = df[feature_cols + ['is_default', 'loan_id', 'issue_date']].copy()
df_processed.to_csv(data_dir / 'processed' / 'loan_processed.csv', index=False, encoding='utf-8')
print(f"✓ 已保存: loan_processed.csv ({df_processed.shape})")

# 保存特征列表
with open(output_dir / 'feature_list.txt', 'w', encoding='utf-8') as f:
    f.write("特征列表\n")
    f.write("=" * 60 + "\n\n")
    for i, feat in enumerate(feature_cols, 1):
        f.write(f"{i}. {feat}\n")
print("✓ 已保存: feature_list.txt")

# 6. 数据摘要
print("\n" + "=" * 60)
print("6. 数据摘要")
print("=" * 60)
print(f"最终数据形状: {df_processed.shape}")
print(f"特征数量: {len(feature_cols)}")
print(f"样本数量: {len(df_processed)}")
print(f"违约样本: {df_processed['is_default'].sum()} ({df_processed['is_default'].mean():.2%})")
print(f"正常样本: {(df_processed['is_default'] == 0).sum()} ({(df_processed['is_default'] == 0).mean():.2%})")

print("\n" + "=" * 60)
print("特征工程完成!")
print("=" * 60)
