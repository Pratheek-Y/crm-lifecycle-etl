SELECT COUNT(*) AS total_leads
FROM leads;
SELECT
    lifecycle_stage,
    COUNT(*) AS total_leads
FROM leads_lifecycle
GROUP BY lifecycle_stage
ORDER BY total_leads DESC;
SELECT
    country,
    COUNT(*) AS total_customers
FROM converted_customers
GROUP BY country
ORDER BY total_customers DESC;
SELECT
    industry,
    COUNT(*) AS total_customers
FROM converted_customers
GROUP BY industry
ORDER BY total_customers DESC;
SELECT
    source,
    COUNT(*) AS converted_customers
FROM converted_customers
GROUP BY source
ORDER BY converted_customers DESC;
SELECT
    l.lead_id,
    l.first_name,
    l.company,
    COUNT(a.lead_id) AS total_activities
FROM leads l
LEFT JOIN activities a
ON l.lead_id = a.lead_id
GROUP BY
    l.lead_id,
    l.first_name,
    l.company
ORDER BY total_activities DESC;
SELECT *
FROM converted_customers
WHERE industry IN (
    SELECT industry
    FROM converted_customers
    GROUP BY industry
    HAVING COUNT(*) > 10
);
SELECT
    industry,
    COUNT(*) AS total_customers,
    RANK() OVER (
        ORDER BY COUNT(*) DESC
    ) AS industry_rank
FROM converted_customers
GROUP BY industry;
SELECT
    first_name,
    company,
    company_size,
    ROW_NUMBER() OVER (
        ORDER BY company_size DESC
    ) AS row_num
FROM converted_customers
WHERE company_size IS NOT NULL;
