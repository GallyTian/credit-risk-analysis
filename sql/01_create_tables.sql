-- ============================================
-- 信贷风险分析 - Hive 建表脚本
-- ============================================

-- 1. 创建原始贷款数据表
CREATE TABLE IF NOT EXISTS loan_raw (
    loan_id STRING COMMENT '贷款ID',
    issue_date STRING COMMENT '放款日期',
    loan_amount INT COMMENT '贷款金额',
    term INT COMMENT '期限(月)',
    interest_rate DECIMAL(5,2) COMMENT '利率(%)',
    grade STRING COMMENT '信用等级(A-G)',
    annual_income INT COMMENT '年收入',
    employment_length INT COMMENT '工作年限',
    home_ownership STRING COMMENT '住房情况',
    dti DECIMAL(5,2) COMMENT '负债收入比',
    delinquency_2years INT COMMENT '2年内逾期次数',
    inquiries_6months INT COMMENT '6个月内查询次数',
    open_accounts INT COMMENT '开放账户数',
    total_accounts INT COMMENT '总账户数',
    loan_status STRING COMMENT '贷款状态'
)
ROW FORMAT DELIMITED
FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/user/hive/warehouse/credit_risk/loan_raw'
TBLPROPERTIES ('skip.header.line.count'='1');

-- 2. 创建清洗后的贷款数据表
CREATE TABLE IF NOT EXISTS loan_cleaned (
    loan_id STRING COMMENT '贷款ID',
    issue_date DATE COMMENT '放款日期',
    issue_year INT COMMENT '放款年份',
    issue_month INT COMMENT '放款月份',
    loan_amount INT COMMENT '贷款金额',
    term INT COMMENT '期限(月)',
    interest_rate DECIMAL(5,2) COMMENT '利率(%)',
    grade STRING COMMENT '信用等级',
    annual_income INT COMMENT '年收入',
    employment_length INT COMMENT '工作年限',
    home_ownership STRING COMMENT '住房情况',
    dti DECIMAL(5,2) COMMENT '负债收入比',
    delinquency_2years INT COMMENT '2年内逾期次数',
    inquiries_6months INT COMMENT '6个月内查询次数',
    open_accounts INT COMMENT '开放账户数',
    total_accounts INT COMMENT '总账户数',
    loan_status STRING COMMENT '贷款状态',
    is_default INT COMMENT '是否违约(1=违约,0=正常)'
)
STORED AS PARQUET
LOCATION '/user/hive/warehouse/credit_risk/loan_cleaned';

-- 3. 创建违约分析结果表
CREATE TABLE IF NOT EXISTS default_analysis (
    analysis_type STRING COMMENT '分析类型',
    category STRING COMMENT '分类',
    total_loans INT COMMENT '总贷款数',
    default_count INT COMMENT '违约数',
    default_rate DECIMAL(5,4) COMMENT '违约率',
    avg_loan_amount DECIMAL(10,2) COMMENT '平均贷款金额',
    avg_interest_rate DECIMAL(5,2) COMMENT '平均利率'
)
STORED AS PARQUET
LOCATION '/user/hive/warehouse/credit_risk/default_analysis';
