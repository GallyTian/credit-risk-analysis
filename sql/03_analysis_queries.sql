-- ============================================
-- 信贷风险分析 - Hive 分析查询脚本
-- ============================================

-- ============================================
-- 1. 基础统计分析
-- ============================================

-- 1.1 各信用等级违约率
INSERT INTO TABLE default_analysis
SELECT 
    'grade_analysis' AS analysis_type,
    grade AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY grade
ORDER BY grade;

-- 1.2 各年份违约趋势
INSERT INTO TABLE default_analysis
SELECT 
    'yearly_trend' AS analysis_type,
    CAST(issue_year AS STRING) AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY issue_year
ORDER BY issue_year;

-- 1.3 各月份违约趋势
INSERT INTO TABLE default_analysis
SELECT 
    'monthly_trend' AS analysis_type,
    CONCAT(CAST(issue_year AS STRING), '-', LPAD(CAST(issue_month AS STRING), 2, '0')) AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY issue_year, issue_month
ORDER BY issue_year, issue_month;

-- ============================================
-- 2. 风险因素分析
-- ============================================

-- 2.1 收入分段违约率
INSERT INTO TABLE default_analysis
SELECT 
    'income_segment' AS analysis_type,
    CASE 
        WHEN annual_income < 50000 THEN '低 (<50K)'
        WHEN annual_income < 100000 THEN '中 (50K-100K)'
        ELSE '高 (>=100K)'
    END AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY 
    CASE 
        WHEN annual_income < 50000 THEN '低 (<50K)'
        WHEN annual_income < 100000 THEN '中 (50K-100K)'
        ELSE '高 (>=100K)'
    END
ORDER BY category;

-- 2.2 DTI 分段违约率
INSERT INTO TABLE default_analysis
SELECT 
    'dti_segment' AS analysis_type,
    CASE 
        WHEN dti < 10 THEN '低 (<10%)'
        WHEN dti < 20 THEN '中低 (10-20%)'
        WHEN dti < 30 THEN '中高 (20-30%)'
        ELSE '高 (>=30%)'
    END AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY 
    CASE 
        WHEN dti < 10 THEN '低 (<10%)'
        WHEN dti < 20 THEN '中低 (10-20%)'
        WHEN dti < 30 THEN '中高 (20-30%)'
        ELSE '高 (>=30%)'
    END
ORDER BY category;

-- 2.3 逾期记录影响分析
INSERT INTO TABLE default_analysis
SELECT 
    'delinquency_analysis' AS analysis_type,
    CASE 
        WHEN delinquency_2years = 0 THEN '无逾期'
        WHEN delinquency_2years = 1 THEN '1次逾期'
        WHEN delinquency_2years = 2 THEN '2次逾期'
        ELSE '多次逾期(>=3)'
    END AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY 
    CASE 
        WHEN delinquency_2years = 0 THEN '无逾期'
        WHEN delinquency_2years = 1 THEN '1次逾期'
        WHEN delinquency_2years = 2 THEN '2次逾期'
        ELSE '多次逾期(>=3)'
    END
ORDER BY category;

-- 2.4 住房情况违约率
INSERT INTO TABLE default_analysis
SELECT 
    'home_ownership_analysis' AS analysis_type,
    home_ownership AS category,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate,
    ROUND(AVG(loan_amount), 2) AS avg_loan_amount,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate
FROM loan_cleaned
GROUP BY home_ownership
ORDER BY home_ownership;

-- ============================================
-- 3. 交叉分析
-- ============================================

-- 3.1 信用等级 × 收入分段 违约率
SELECT 
    grade,
    CASE 
        WHEN annual_income < 50000 THEN '低 (<50K)'
        WHEN annual_income < 100000 THEN '中 (50K-100K)'
        ELSE '高 (>=100K)'
    END AS income_segment,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate
FROM loan_cleaned
GROUP BY 
    grade,
    CASE 
        WHEN annual_income < 50000 THEN '低 (<50K)'
        WHEN annual_income < 100000 THEN '中 (50K-100K)'
        ELSE '高 (>=100K)'
    END
ORDER BY grade, income_segment;

-- 3.2 信用等级 × DTI 违约率
SELECT 
    grade,
    CASE 
        WHEN dti < 20 THEN '低DTI (<20%)'
        ELSE '高DTI (>=20%)'
    END AS dti_segment,
    COUNT(*) AS total_loans,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate
FROM loan_cleaned
GROUP BY 
    grade,
    CASE 
        WHEN dti < 20 THEN '低DTI (<20%)'
        ELSE '高DTI (>=20%)'
    END
ORDER BY grade, dti_segment;

-- ============================================
-- 4. 高风险客户识别
-- ============================================

-- 4.1 高风险客户特征
SELECT 
    loan_id,
    grade,
    loan_amount,
    interest_rate,
    annual_income,
    dti,
    delinquency_2years,
    inquiries_6months,
    is_default
FROM loan_cleaned
WHERE is_default = 1
  AND (
      grade IN ('E', 'F', 'G')
      OR dti > 30
      OR delinquency_2years >= 3
      OR inquiries_6months >= 5
  )
ORDER BY interest_rate DESC
LIMIT 100;

-- 4.2 各风险等级客户分布
SELECT 
    CASE 
        WHEN grade IN ('A', 'B') AND dti < 20 AND delinquency_2years = 0 THEN '低风险'
        WHEN grade IN ('C', 'D') OR (dti >= 20 AND dti < 35) THEN '中风险'
        ELSE '高风险'
    END AS risk_level,
    COUNT(*) AS customer_count,
    SUM(is_default) AS default_count,
    ROUND(SUM(is_default) * 1.0 / COUNT(*), 4) AS default_rate
FROM loan_cleaned
GROUP BY 
    CASE 
        WHEN grade IN ('A', 'B') AND dti < 20 AND delinquency_2years = 0 THEN '低风险'
        WHEN grade IN ('C', 'D') OR (dti >= 20 AND dti < 35) THEN '中风险'
        ELSE '高风险'
    END
ORDER BY risk_level;
