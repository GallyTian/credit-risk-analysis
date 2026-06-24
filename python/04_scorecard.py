"""
信贷风险分析 - 信用评分卡
基于逻辑回归模型生成标准信用评分卡
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# 设置路径
data_dir = Path(r'D:\Projects\credit-risk-analysis\data')
output_dir = Path(r'D:\Projects\credit-risk-analysis\output')
output_dir.mkdir(parents=True, exist_ok=True)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 1. 加载数据
print("=" * 60)
print("1. 加载数据")
print("=" * 60)
df = pd.read_csv(data_dir / 'processed' / 'loan_processed.csv')
print(f"数据形状: {df.shape}")

# 2. 定义评分卡参数
print("\n" + "=" * 60)
print("2. 评分卡参数设置")
print("=" * 60)

# 基础分数设置
base_score = 600  # 基础分
pdo = 50  # Points to Double the Odds（ odds 翻倍时增加的分数）

# 计算转换系数
factor = pdo / np.log(2)
offset = base_score - factor * np.log(1)  # 假设基准 odds = 1

print(f"基础分数: {base_score}")
print(f"PDO: {pdo}")
print(f"Factor: {factor:.2f}")
print(f"Offset: {offset:.2f}")

# 3. 准备建模数据
print("\n" + "=" * 60)
print("3. 准备建模数据")
print("=" * 60)

# 排除非特征列
exclude_cols = ['loan_id', 'issue_date', 'is_default']
feature_cols = [c for c in df.columns if c not in exclude_cols]

X = df[feature_cols].fillna(0)
y = df['is_default']

# 4. 训练逻辑回归模型
print("\n" + "=" * 60)
print("4. 训练逻辑回归模型")
print("=" * 60)

from sklearn.linear_model import LogisticRegression

model = LogisticRegression(
    max_iter=1000,
    class_weight='balanced',
    random_state=42
)
model.fit(X, y)

# 获取系数
coefficients = model.coef_[0]
intercept = model.intercept_[0]

print(f"模型截距: {intercept:.4f}")
print(f"\n特征系数:")
for feat, coef in zip(feature_cols, coefficients):
    print(f"  {feat}: {coef:.4f}")

# 5. 计算每个特征的分数贡献
print("\n" + "=" * 60)
print("5. 计算评分卡")
print("=" * 60)

# 计算每个特征的分数
score_card = pd.DataFrame({
    'feature': feature_cols,
    'coefficient': coefficients,
    'score_contribution': coefficients * factor
})

# 计算基础分分配
base_score_per_feature = offset / len(feature_cols)
score_card['base_score'] = base_score_per_feature

# 计算总分 = 基础分 + 各特征分数贡献
score_card['total_score'] = score_card['base_score'] + score_card['score_contribution']

print("\n评分卡详情:")
print(score_card.to_string(index=False))

# 6. 计算每个样本的信用评分
print("\n" + "=" * 60)
print("6. 计算信用评分")
print("=" * 60)

# 计算每个样本的评分
sample_scores = pd.DataFrame()
sample_scores['loan_id'] = df['loan_id']
sample_scores['actual_status'] = y

# 计算总分
total_score = np.full(len(df), offset)
for i, feat in enumerate(feature_cols):
    total_score += coefficients[i] * factor * X[feat].values

sample_scores['credit_score'] = np.round(total_score, 0).astype(int)

# 评分分段
sample_scores['score_level'] = pd.cut(
    sample_scores['credit_score'],
    bins=[0, 300, 500, 600, 700, 800, 1000],
    labels=['极差', '较差', '一般', '良好', '优秀', '极好']
)

# 统计各分段分布
print("\n信用评分分布:")
score_distribution = sample_scores.groupby('score_level').agg({
    'credit_score': ['count', 'mean'],
    'actual_status': 'mean'
}).round(2)
score_distribution.columns = ['样本数', '平均分', '违约率']
print(score_distribution)

# 7. 可视化
print("\n" + "=" * 60)
print("7. 生成可视化图表")
print("=" * 60)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 7.1 评分分布直方图
axes[0, 0].hist(sample_scores['credit_score'], bins=50, color='steelblue', edgecolor='black', alpha=0.7)
axes[0, 0].set_title('信用评分分布')
axes[0, 0].set_xlabel('信用评分')
axes[0, 0].set_ylabel('频数')
axes[0, 0].grid(axis='y', alpha=0.3)
axes[0, 0].axvline(sample_scores['credit_score'].mean(), color='red', linestyle='--', 
                   label=f'平均分: {sample_scores["credit_score"].mean():.0f}')
axes[0, 0].legend()

# 7.2 评分与违约率关系
score_bins = pd.cut(sample_scores['credit_score'], bins=20)
score_vs_default = sample_scores.groupby(score_bins, observed=True).agg({
    'actual_status': 'mean'
}).reset_index()
score_vs_default['score_mid'] = score_vs_default['credit_score'].apply(lambda x: x.mid)

axes[0, 1].plot(score_vs_default['score_mid'], score_vs_default['actual_status'], 
                marker='o', linewidth=2, color='coral')
axes[0, 1].set_title('信用评分 vs 违约率')
axes[0, 1].set_xlabel('信用评分')
axes[0, 1].set_ylabel('违约率')
axes[0, 1].grid(alpha=0.3)

# 7.3 评分等级分布饼图
level_counts = sample_scores['score_level'].value_counts()
axes[1, 0].pie(level_counts, labels=level_counts.index, autopct='%1.1f%%', 
               colors=['#ff6b6b', '#ffa07a', '#ffd700', '#98fb98', '#87ceeb', '#9370db'])
axes[1, 0].set_title('信用评分等级分布')

# 7.4 各等级违约率
level_default = sample_scores.groupby('score_level', observed=True)['actual_status'].mean()
axes[1, 1].bar(level_default.index, level_default.values, color='steelblue')
axes[1, 1].set_title('各评分等级违约率')
axes[1, 1].set_xlabel('评分等级')
axes[1, 1].set_ylabel('违约率')
axes[1, 1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / 'scorecard_analysis.png', dpi=150, bbox_inches='tight')
print("✓ 已保存: scorecard_analysis.png")

# 8. 保存评分卡结果
print("\n" + "=" * 60)
print("8. 保存评分卡结果")
print("=" * 60)

# 保存评分卡
score_card.to_csv(output_dir / 'scorecard.csv', index=False, encoding='utf-8')
print("✓ 已保存: scorecard.csv")

# 保存样本评分
sample_scores.to_csv(output_dir / 'credit_scores.csv', index=False, encoding='utf-8')
print("✓ 已保存: credit_scores.csv")

# 保存评分卡说明
with open(output_dir / 'scorecard_readme.txt', 'w', encoding='utf-8') as f:
    f.write("信用评分卡说明\n")
    f.write("=" * 60 + "\n\n")
    f.write(f"基础分数: {base_score}\n")
    f.write(f"PDO (Points to Double the Odds): {pdo}\n")
    f.write(f"Factor: {factor:.2f}\n")
    f.write(f"Offset: {offset:.2f}\n\n")
    
    f.write("评分计算公式:\n")
    f.write("信用评分 = Offset + Σ(特征系数 × Factor × 特征值)\n\n")
    
    f.write("评分等级说明:\n")
    f.write("  - 极差 (0-300): 高风险，建议拒绝\n")
    f.write("  - 较差 (300-500): 较高风险，谨慎审批\n")
    f.write("  - 一般 (500-600): 中等风险，标准审批\n")
    f.write("  - 良好 (600-700): 较低风险，优先审批\n")
    f.write("  - 优秀 (700-800): 低风险，优惠利率\n")
    f.write("  - 极好 (800+): 优质客户，VIP 服务\n")

print("✓ 已保存: scorecard_readme.txt")

print("\n" + "=" * 60)
print("评分卡生成完成!")
print("=" * 60)
