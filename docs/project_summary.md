# Project Summary

## English Project Summary

BRFSS Diabetes Risk Factor Analysis is a statistical analysis project using BRFSS 2015 health survey data to examine factors associated with binary diabetes status. The project compares diabetes and no-diabetes groups through descriptive statistics and fits a multivariable logistic regression model to estimate adjusted odds ratios for health conditions, health behaviors, and demographic variables. The analysis emphasizes interpretable statistical results rather than clinical diagnosis or complex prediction modeling.

## Chinese Project Summary

本项目基于 BRFSS 2015 健康调查数据，分析糖尿病状态与高血压、高胆固醇、BMI、运动、吸烟、年龄、教育和收入等变量之间的统计相关性。项目通过描述统计比较 diabetes 和 no diabetes 两组差异，并使用多变量 logistic regression 估计调整后的 odds ratio，重点展示数据分析、统计解释和结果表达能力，不把项目包装成医学诊断或因果研究。

## Resume Bullets in English

- Conducted descriptive analysis on 253,680 BRFSS 2015 survey records to compare diabetes and no-diabetes groups across health, behavior, and demographic indicators.
- Fitted a multivariable logistic regression model using Python and statsmodels to estimate adjusted odds ratios, 95% confidence intervals, and p-values.
- Translated statistical outputs into practical insights, distinguishing statistical significance from effect size and avoiding causal or diagnostic claims.

## Resume Bullets in Chinese

- 基于 253,680 条 BRFSS 2015 健康调查记录，完成 diabetes 与 no diabetes 两组在健康、行为和人口统计变量上的描述统计比较。
- 使用 Python 和 statsmodels 建立多变量 logistic regression，输出并解释调整后的 odds ratio、95% 置信区间和 p-value。
- 将统计结果转化为清晰的分析结论，区分统计显著性和实际影响大小，避免将相关性误写为因果关系。

## 1-minute Chinese Interview Script

这个项目是我把课程项目整理成作品集后的一个统计分析项目，使用 BRFSS 2015 健康调查数据，研究糖尿病状态和一些健康、行为、人口统计变量之间的关系。我的目标不是做医学诊断，也不是做复杂预测模型，而是用数据分析方法解释变量之间的统计相关性。

我先做了 diabetes 和 no diabetes 两组的描述统计，比如高血压比例、高胆固醇比例、BMI 均值、运动比例、年龄、教育和收入。然后我用 logistic regression 建了一个多变量模型，把 HighBP、HighChol、BMI、PhysActivity、Smoker、Sex、Age、Education、Income 同时放进去，输出 odds ratio、95% confidence interval 和 p-value。

结果上，高血压、高胆固醇和 BMI 都和更高的 diabetes odds 相关，身体活动和更低的 diabetes odds 相关。Smoking 虽然统计显著，但 OR 接近 1，说明实际影响可能比较小。这个项目主要体现的是数据清洗、分组比较、统计建模和把模型结果讲成人能听懂的分析结论。

## 2-minute Chinese Interview Script

这个项目叫 BRFSS Diabetes Risk Factor Analysis，是一个基于 BRFSS 2015 健康调查数据的统计分析项目。它的核心问题是：糖尿病状态和高血压、高胆固醇、BMI、身体活动、吸烟、年龄、教育、收入这些变量之间有什么统计相关性。

我把它定位成数据分析作品集，而不是医学诊断模型。因为数据是观察性调查数据，所以我在文档里一直使用 associated with，不写 causes，也不说模型可以诊断糖尿病。

分析流程上，我先用 Python 做数据读取和变量选择。然后输出 data overview，确认完整数据有 253,680 条记录，其中 diabetes group 有 35,346 条，占 13.93%。接着做描述统计，比较 diabetes 和 no diabetes 两组。比如 diabetes 组的 HighBP 比例是 75.27%，no diabetes 组是 37.66%；HighChol 是 67.01% vs 38.43%；BMI 均值是 31.94 vs 27.81；身体活动比例则是 diabetes 组更低。

之后我使用 statsmodels 建立多变量 logistic regression。目标变量是 `Diabetes_binary`，解释变量包括 HighBP、HighChol、BMI、PhysActivity、Smoker、Sex、Age、Education 和 Income。模型输出 coefficient 后，我把它转换成 odds ratio，并报告 95% confidence interval 和 p-value。

从调整后的结果看，HighBP 的 OR 是 2.54，HighChol 的 OR 是 2.00，说明它们和更高的 diabetes odds 明显相关。BMI 的 OR 是 1.07，表示 BMI 每增加一个单位，diabetes odds 有上升趋势。PhysActivity 的 OR 是 0.78，说明身体活动和更低的 diabetes odds 相关。Smoking 的 p-value 很小，但是 OR 只有 1.06，所以我会解释为统计显著但实际影响较小。

这个项目对数据分析岗位有价值，因为它展示了我不仅能写代码跑模型，还能解释模型结果，区分统计显著和实际意义，并且知道不能把相关性夸大成因果关系。这一点和金融风控、用户行为分析、业务指标分析都很相似。
