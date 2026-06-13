# Libraries 
# install.packages("tidyverse")
# install.packages("tidymodels")
library(tidyverse)
library(tidymodels)

# Data 
df <- read.csv("diabetes_binary_health_indicators_BRFSS2015.csv")

# Output directory
out_dir <- "output"
if (!dir.exists(out_dir)) dir.create(out_dir, recursive = TRUE)

# Quick check
names(df)
head(df)

# Processing 
df <- df %>%
  mutate(
    # outcome
    Diabetes_binary = factor(
      Diabetes_binary,
      levels = c(0, 1),
      labels = c("NoDiabetes", "Diabetes")
    ),

    # binary predictors / covariates
    HighBP = factor(HighBP, levels = c(0, 1), labels = c("No", "Yes")),
    HighChol = factor(HighChol, levels = c(0, 1), labels = c("No", "Yes")),
    PhysActivity = factor(PhysActivity, levels = c(0, 1), labels = c("No", "Yes")),
    Smoker = factor(Smoker, levels = c(0, 1), labels = c("No", "Yes")),
    Sex = factor(Sex, levels = c(0, 1), labels = c("Female", "Male")),

    # grouped categorical variables
    Age = factor(Age),
    Education = factor(Education),
    Income = factor(Income),

    # continuous variable
    BMI = as.numeric(BMI)
  )

# Descriptives
diabetes_dist <- as.data.frame(table(df$Diabetes_binary))
diabetes_dist$Percent <- round(100 * diabetes_dist$Freq / sum(diabetes_dist$Freq), 2)

highbp_tab <- as.data.frame.matrix(table(df$HighBP, df$Diabetes_binary))
highchol_tab <- as.data.frame.matrix(table(df$HighChol, df$Diabetes_binary))
physact_tab <- as.data.frame.matrix(table(df$PhysActivity, df$Diabetes_binary))
smoker_tab <- as.data.frame.matrix(table(df$Smoker, df$Diabetes_binary))
sex_tab <- as.data.frame.matrix(table(df$Sex, df$Diabetes_binary))

bmi_mean <- aggregate(BMI ~ Diabetes_binary, data = df, mean)
bmi_sd <- aggregate(BMI ~ Diabetes_binary, data = df, sd)

# Export descriptives
write.csv(diabetes_dist, file.path(out_dir, "diabetes_distribution.csv"), row.names = FALSE)
write.csv(highbp_tab, file.path(out_dir, "table_highbp.csv"))
write.csv(highchol_tab, file.path(out_dir, "table_highchol.csv"))
write.csv(physact_tab, file.path(out_dir, "table_physactivity.csv"))
write.csv(smoker_tab, file.path(out_dir, "table_smoker.csv"))
write.csv(sex_tab, file.path(out_dir, "table_sex.csv"))
write.csv(bmi_mean, file.path(out_dir, "bmi_mean_by_group.csv"), row.names = FALSE)
write.csv(bmi_sd, file.path(out_dir, "bmi_sd_by_group.csv"), row.names = FALSE)

# Model
model_main <- glm(
  Diabetes_binary ~ HighBP + HighChol + BMI + PhysActivity + Smoker + Sex + Age + Education + Income,
  data = df,
  family = binomial()
)

summary(model_main)

# OR + 95% Wald CIs + p-values
results_table <- tidy(model_main) %>%
  mutate(
    OR = exp(estimate),
    CI_lower = exp(estimate - 1.96 * std.error),
    CI_upper = exp(estimate + 1.96 * std.error),
    p_value = 2 * (1 - pnorm(abs(estimate / std.error)))
  ) %>%
  transmute(
    Variable = term,
    Coefficient = estimate,
    OR = OR,
    CI_lower = CI_lower,
    CI_upper = CI_upper,
    p_value = p_value
  ) %>%
  as.data.frame()

results_table_clean <- subset(results_table, Variable != "(Intercept)")

print(results_table_clean)
write.csv(results_table_clean, file.path(out_dir, "results_table_main_model.csv"), row.names = FALSE)

# Model summary export
sink(file.path(out_dir, "model_summary_main.txt"))
print(summary(model_main))
sink()
