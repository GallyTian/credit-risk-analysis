# 信贷风险分析项目

基于 Python + SQL + Hive 的端到端信贷违约预测与信用评分卡系统。

## 📊 项目概述

本项目实现了一个完整的信贷风险分析流程，从数据准备、探索性分析、特征工程、建模预测到信用评分卡生成，覆盖风控业务的核心环节。

**分析目标**：预测信贷用户违约概率，生成信用评分，辅助风控决策。

## 🗂️ 项目结构

```
credit-risk-analysis/
├── data/                          # 数据目录
│   ├── raw/                       # 原始数据
│   │   └── loan_data_2023_2025.csv
│   └── processed/                 # 处理后数据
│       └── loan_processed.csv
├── sql/                           # Hive SQL 脚本
│   ├── 01_create_tables.sql       # 建表语句
│   ├── 02_etl_cleaning.sql        # 数据清洗
│   └── 03_analysis_queries.sql    # 分析查询
├── python/                        # Python 分析脚本
│   ├── 01_data_explore.py         # 探索性分析 (EDA)
│   ├── 02_feature_engineering.py  # 特征工程
│   ├── 03_model.py                # 建模预测 (LR + XGBoost)
│   └── 04_scorecard.py            # 信用评分卡
└── output/                        # 输出结果
    ├── *.png                      # 可视化图表
    ├── *.csv                      # 分析结果
    └── scorecard.csv              # 评分卡
```

## 📈 数据集说明

### 数据来源
模拟 Lending Club 风格的信贷数据，时间范围：**2023-01-01 至 2025-12-31**

### 数据规模
- **样本数量**：10,000 条贷款记录
- **违约率**：约 6.5%
- **特征数量**：15 个原始特征 + 10 个衍生特征

### 字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| loan_id | STRING | 贷款唯一标识 |
| issue_date | DATE | 放款日期 |
| loan_amount | INT | 贷款金额（元） |
| term | INT | 贷款期限（月） |
| interest_rate | DECIMAL | 年利率（%） |
| grade | STRING | 信用等级（A-G，A最优） |
| annual_income | INT | 年收入（元） |
| employment_length | INT | 工作年限 |
| home_ownership | STRING | 住房情况（OWN/MORTGAGE/RENT/OTHER） |
| dti | DECIMAL | 负债收入比（%） |
| delinquency_2years | INT | 2年内逾期次数 |
| inquiries_6months | INT | 6个月内征信查询次数 |
| open_accounts | INT | 当前开放账户数 |
| total_accounts | INT | 总账户数 |
| loan_status | STRING | 贷款状态（Fully Paid/Charged Off） |

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装 Python 依赖
pip install pandas numpy matplotlib seaborn scikit-learn xgboost

# Hive 环境（可选，用于 SQL 分析）
# 确保已安装 Hive 并配置好 HDFS
```

### 2. 运行 Python 分析

```bash
# 进入项目目录
cd credit-risk-analysis

# 步骤 1：数据探索性分析
python python/01_data_explore.py

# 步骤 2：特征工程
python python/02_feature_engineering.py

# 步骤 3：建模预测
python python/03_model.py

# 步骤 4：生成信用评分卡
python python/04_scorecard.py
```

### 3. 运行 Hive SQL 分析

```bash
# 进入 Hive
hive

# 执行建表
source sql/01_create_tables.sql;

# 执行 ETL（需先上传数据到 HDFS）
source sql/02_etl_cleaning.sql;

# 执行分析查询
source sql/03_analysis_queries.sql;
```

## 📊 分析内容

### 1. 探索性分析 (EDA)
- 各信用等级违约率对比
- 收入分段与违约关系
- DTI（负债收入比）影响分析
- 逾期记录对违约的影响
- 月度违约趋势分析

### 2. 特征工程
- 衍生特征：收入负债比、账户使用率等
- 分箱处理：贷款金额、利率、工作年限等
- 特征编码：信用等级、住房情况等

### 3. 建模预测
- **逻辑回归**：可解释性强，用于评分卡
- **XGBoost**：性能优异，用于特征重要性分析
- 评估指标：AUC、F1-Score、混淆矩阵

### 4. 信用评分卡
- 基于逻辑回归系数生成标准评分卡
- 评分范围：0-1000 分
- 评分等级：极差/较差/一般/良好/优秀/极好
- 支持 PDO（Points to Double the Odds）参数调整

## 📈 核心输出

### 可视化图表
- `feature_analysis.png` - 特征与违约关系分析
- `monthly_trend.png` - 月度违约率趋势
- `correlation_heatmap.png` - 特征相关性热力图
- `model_evaluation.png` - 模型评估（ROC曲线、混淆矩阵、特征重要性）
- `scorecard_analysis.png` - 评分卡分析结果

### 数据结果
- `grade_analysis.csv` - 各信用等级分析
- `income_analysis.csv` - 收入分段分析
- `dti_analysis.csv` - DTI 分段分析
- `model_predictions.csv` - 模型预测结果
- `scorecard.csv` - 信用评分卡
- `credit_scores.csv` - 样本信用评分

## 🎯 业务应用

### 风控决策支持
1. **贷前审批**：根据信用评分快速筛选客户
2. **风险定价**：根据评分等级制定差异化利率
3. **额度管理**：根据评分调整授信额度
4. **预警监控**：监控评分变化，及时预警

### 评分等级建议
| 评分区间 | 等级 | 建议操作 |
|---------|------|---------|
| 0-300 | 极差 | 拒绝申请 |
| 300-500 | 较差 | 谨慎审批，提高利率 |
| 500-600 | 一般 | 标准审批 |
| 600-700 | 良好 | 优先审批，标准利率 |
| 700-800 | 优秀 | 优惠利率，提高额度 |
| 800+ | 极好 | VIP 服务，最高额度 |

## 📝 技术栈

- **Python**：pandas, numpy, scikit-learn, xgboost, matplotlib, seaborn
- **SQL/Hive**：数据清洗、聚合分析、复杂查询
- **数据可视化**：Matplotlib, Seaborn

## 🔧 扩展建议

1. **特征优化**：引入更多业务特征（如历史还款行为、社交网络特征）
2. **模型升级**：尝试 LightGBM、CatBoost 等更先进的算法
3. **实时评分**：部署模型 API，支持实时信用评分
4. **A/B 测试**：对比不同评分卡策略的业务效果
5. **监控体系**：建立模型性能监控，定期重训练

## 📄 许可证

本项目仅用于学习和研究目的。

## 📧 联系方式

如有问题，欢迎提 Issue 或 PR。
