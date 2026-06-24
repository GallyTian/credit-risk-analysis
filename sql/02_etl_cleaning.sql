-- ============================================
-- 信贷风险分析 - Hive ETL 数据清洗脚本
-- ============================================

-- 1. 加载原始数据到 loan_raw 表
LOAD DATA LOCAL INPATH '/path/to/loan_data_2023_2025.csv'
INTO TABLE loan_raw;

-- 2. 数据清洗并插入 loan_cleaned 表
INSERT OVERWRITE TABLE loan_cleaned
SELECT 
    loan_id,
    -- 日期转换
    TO_DATE(issue_date) AS issue_date,
    YEAR(TO_DATE(issue_date)) AS issue_year,
    MONTH(TO_DATE(issue_date)) AS issue_month,
    
    -- 数值清洗（去除异常值）
    CASE 
        WHEN loan_amount < 1000 OR loan_amount > 100000 THEN NULL
        ELSE loan_amount 
    END AS loan_amount,
    
    CASE 
        WHEN term NOT IN (36, 60) THEN NULL
        ELSE term 
    END AS term,
    
    CASE 
        WHEN interest_rate < 0 OR interest_rate > 50 THEN NULL
        ELSE interest_rate 
    END AS interest_rate,
    
    grade,
    
    CASE 
        WHEN annual_income < 0 OR annual_income > 1000000 THEN NULL
        ELSE annual_income 
    END AS annual_income,
    
    CASE 
        WHEN employment_length < 0 OR employment_length > 50 THEN NULL
        ELSE employment_length 
    END AS employment_length,
    
    home_ownership,
    
    CASE 
        WHEN dti < 0 OR dti > 100 THEN NULL
        ELSE dti 
    END AS dti,
    
    CASE 
        WHEN delinquency_2years < 0 THEN 0
        ELSE delinquency_2years 
    END AS delinquency_2years,
    
    CASE 
        WHEN inquiries_6months < 0 THEN 0
        ELSE inquiries_6months 
    END AS inquiries_6months,
    
    CASE 
        WHEN open_accounts < 0 THEN 0
        ELSE open_accounts 
    END AS open_accounts,
    
    CASE 
        WHEN total_accounts < 0 THEN 0
        ELSE total_accounts 
    END AS total_accounts,
    
    loan_status,
    
    -- 目标变量：是否违约
    CASE 
        WHEN loan_status = 'Charged Off' THEN 1
        ELSE 0 
    END AS is_default

FROM loan_raw
WHERE loan_id IS NOT NULL
  AND loan_amount IS NOT NULL
  AND loan_status IS NOT NULL;

-- 3. 数据质量检查
SELECT 
    '数据总量' AS check_item,
    COUNT(*) AS value
FROM loan_cleaned

UNION ALL

SELECT 
    '违约样本数' AS check_item,
    SUM(is_default) AS value
FROM loan_cleaned

UNION ALL

SELECT 
    '违约率' AS check_item,
    ROUND(SUM(is_default) * 100.0 / COUNT(*), 2) AS value
FROM loan_cleaned

UNION ALL

SELECT 
    '缺失值统计(loan_amount)' AS check_item,
    SUM(CASE WHEN loan_amount IS NULL THEN 1 ELSE 0 END) AS value
FROM loan_cleaned;
