# Cross-language verification of the reduced-form specification.
#
# This script reproduces analytics/elasticity/reduced_form.py in R using
# `fixest`. CI runs both Python and R on the same fixture and asserts the
# point estimates agree to 1e-4. See `analytics/tests/test_cross_language.py`.
#
# Usage:
#   Rscript analytics/R/fixest_specs.R <duckdb_path> <domain_id>

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) {
  stop("Usage: Rscript fixest_specs.R <duckdb_path> <domain_id>")
}
db_path <- args[[1]]
domain_id <- args[[2]]

# Lazy install if needed.
needed <- c("DBI", "duckdb", "fixest", "jsonlite")
for (pkg in needed) {
  if (!requireNamespace(pkg, quietly = TRUE)) {
    install.packages(pkg, repos = "https://cloud.r-project.org")
  }
}
suppressPackageStartupMessages({
  library(DBI)
  library(duckdb)
  library(fixest)
  library(jsonlite)
})

con <- dbConnect(duckdb::duckdb(), dbdir = db_path, read_only = TRUE)
df <- dbGetQuery(
  con,
  sprintf(
    "SELECT month, effort_primary, capability_index
       FROM keo.mart_monthly_panel
       WHERE domain_id = '%s'
       ORDER BY month",
    domain_id
  )
)
dbDisconnect(con, shutdown = TRUE)

df$log_effort <- log(df$effort_primary)
df$month_of_year <- format(as.Date(df$month), "%m")
df$trend <- seq_len(nrow(df))

m <- feols(log_effort ~ capability_index + trend | month_of_year, data = df)
beta_hat <- coef(m)["capability_index"]
beta_se <- se(m)["capability_index"]

denom <- -0.5 * (1.0 + 1.0 / 1.0)
epsilon_hat <- beta_hat / denom

cat(toJSON(list(
  domain_id   = domain_id,
  beta_hat    = unname(beta_hat),
  beta_se     = unname(beta_se),
  epsilon_hat = unname(epsilon_hat)
), auto_unbox = TRUE), "\n")
