"""
信贷风险分析 - 建模预测
使用逻辑回归和 XGBoost 进行违约预测
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    roc_curve, precision_recall_curve, f1_score
)

# 尝试导入 XGBoost
try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False
    print("警告: xgboost 未安装，将仅使用逻辑回归。可运行: pip install xgboost")

# 设置路径
data_dir = Path(r'D:\Projects\credit-risk-analysis\data')
output_dir = Path(r'D:\Projects\credit-risk-analysis\output')
output_dir.mkdir(parents=True, exist_ok=True)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 1. 加载处理后的数据
print("=" * 60)
print("1. 加载数据")
print("=" * 60)
df = pd.read_csv(data_dir / 'processed' / 'loan_processed.csv')
print(f"数据形状: {df.shape}")

# 2. 准备特征和标签
print("\n" + "=" * 60)
print("2. 准备特征和标签")
print("=" * 60)

# 排除非特征列
exclude_cols = ['loan_id', 'issue_date', 'is_default']
feature_cols = [c for c in df.columns if c not in exclude_cols]

X = df[feature_cols].fillna(0)
y = df['is_default']

print(f"特征数量: {X.shape[1]}")
print(f"样本数量: {X.shape[0]}")
print(f"违约率: {y.mean():.2%}")

# 3. 划分训练集和测试集
print("\n" + "=" * 60)
print("3. 划分数据集")
print("=" * 60)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)
print(f"训练集: {X_train.shape[0]} 样本")
print(f"测试集: {X_test.shape[0]} 样本")

# 4. 特征标准化
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 5. 逻辑回归模型
print("\n" + "=" * 60)
print("5. 逻辑回归模型")
print("=" * 60)

lr_model = LogisticRegression(
    max_iter=1000,
    class_weight='balanced',
    random_state=42
)
lr_model.fit(X_train_scaled, y_train)

# 预测
lr_pred = lr_model.predict(X_test_scaled)
lr_prob = lr_model.predict_proba(X_test_scaled)[:, 1]

# 评估
print("\n逻辑回归评估结果:")
print(classification_report(y_test, lr_pred))
print(f"AUC: {roc_auc_score(y_test, lr_prob):.4f}")
print(f"F1-Score: {f1_score(y_test, lr_pred):.4f}")

# 6. XGBoost 模型
if XGB_AVAILABLE:
    print("\n" + "=" * 60)
    print("6. XGBoost 模型")
    print("=" * 60)
    
    xgb_model = XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        scale_pos_weight=(y_train == 0).sum() / (y_train == 1).sum(),
        random_state=42,
        eval_metric='auc'
    )
    xgb_model.fit(X_train, y_train)
    
    # 预测
    xgb_pred = xgb_model.predict(X_test)
    xgb_prob = xgb_model.predict_proba(X_test)[:, 1]
    
    # 评估
    print("\nXGBoost 评估结果:")
    print(classification_report(y_test, xgb_pred))
    print(f"AUC: {roc_auc_score(y_test, xgb_prob):.4f}")
    print(f"F1-Score: {f1_score(y_test, xgb_pred):.4f}")

# 7. 可视化
print("\n" + "=" * 60)
print("7. 生成可视化图表")
print("=" * 60)

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 7.1 ROC 曲线
fpr_lr, tpr_lr, _ = roc_curve(y_test, lr_prob)
auc_lr = roc_auc_score(y_test, lr_prob)
axes[0, 0].plot(fpr_lr, tpr_lr, label=f'LR (AUC={auc_lr:.3f})', color='blue')

if XGB_AVAILABLE:
    fpr_xgb, tpr_xgb, _ = roc_curve(y_test, xgb_prob)
    auc_xgb = roc_auc_score(y_test, xgb_prob)
    axes[0, 0].plot(fpr_xgb, tpr_xgb, label=f'XGB (AUC={auc_xgb:.3f})', color='red')

axes[0, 0].plot([0, 1], [0, 1], 'k--', alpha=0.5)
axes[0, 0].set_title('ROC 曲线')
axes[0, 0].set_xlabel('FPR')
axes[0, 0].set_ylabel('TPR')
axes[0, 0].legend()
axes[0, 0].grid(alpha=0.3)

# 7.2 混淆矩阵
cm = confusion_matrix(y_test, lr_pred)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[0, 1])
axes[0, 1].set_title('逻辑回归 - 混淆矩阵')
axes[0, 1].set_xlabel('预测值')
axes[0, 1].set_ylabel('真实值')

# 7.3 特征重要性（逻辑回归系数）
lr_coef = pd.DataFrame({
    'feature': feature_cols,
    'coefficient': lr_model.coef_[0]
}).sort_values('coefficient', key=abs, ascending=False).head(10)

axes[1, 0].barh(lr_coef['feature'], lr_coef['coefficient'], color='steelblue')
axes[1, 0].set_title('逻辑回归 - 特征重要性 (Top 10)')
axes[1, 0].set_xlabel('系数绝对值')
axes[1, 0].grid(axis='x', alpha=0.3)

# 7.4 特征重要性（XGBoost）
if XGB_AVAILABLE:
    xgb_imp = pd.DataFrame({
        'feature': feature_cols,
        'importance': xgb_model.feature_importances_
    }).sort_values('importance', ascending=False).head(10)
    
    axes[1, 1].barh(xgb_imp['feature'], xgb_imp['importance'], color='coral')
    axes[1, 1].set_title('XGBoost - 特征重要性 (Top 10)')
    axes[1, 1].set_xlabel('重要性')
    axes[1, 1].grid(axis='x', alpha=0.3)
else:
    # 用 Precision-Recall 曲线替代
    precision, recall, _ = precision_recall_curve(y_test, lr_prob)
    axes[1, 1].plot(recall, precision, color='blue')
    axes[1, 1].set_title('Precision-Recall 曲线')
    axes[1, 1].set_xlabel('Recall')
    axes[1, 1].set_ylabel('Precision')
    axes[1, 1].grid(alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / 'model_evaluation.png', dpi=150, bbox_inches='tight')
print("✓ 已保存: model_evaluation.png")

# 8. 保存模型结果
print("\n" + "=" * 60)
print("8. 保存模型结果")
print("=" * 60)

# 保存预测结果
results = pd.DataFrame({
    'loan_id': df.loc[X_test.index, 'loan_id'].values,
    'actual': y_test.values,
    'lr_probability': lr_prob,
    'lr_prediction': lr_pred
})

if XGB_AVAILABLE:
    results['xgb_probability'] = xgb_prob
    results['xgb_prediction'] = xgb_pred

results.to_csv(output_dir / 'model_predictions.csv', index=False, encoding='utf-8')
print("✓ 已保存: model_predictions.csv")

# 保存特征重要性
lr_coef.to_csv(output_dir / 'lr_feature_importance.csv', index=False, encoding='utf-8')
print("✓ 已保存: lr_feature_importance.csv")

if XGB_AVAILABLE:
    xgb_imp.to_csv(output_dir / 'xgb_feature_importance.csv', index=False, encoding='utf-8')
    print("✓ 已保存: xgb_feature_importance.csv")

print("\n" + "=" * 60)
print("建模完成!")
print("=" * 60)
