#!/usr/bin/env Rscript
# Fallback R script to run pgmm
args <- commandArgs(trailingOnly=TRUE)
if (length(args) < 2) stop('Usage: Rscript scripts/pgmm_run.R <features_csv> <out_csv>')
infile <- args[1]; outfile <- args[2]
list.of.packages <- c('plm','sandwich','lmtest','broom','readr')
new.packages <- list.of.packages[!(list.of.packages %in% installed.packages()[,'Package'])]
if(length(new.packages)){ install.packages(new.packages, repos='https://cloud.r-project.org') }
library(readr); library(plm); library(sandwich)
df <- read_csv(infile, col_types = cols())
df$Date <- as.Date(df$Date); df$symbol <- as.factor(df$symbol)
df <- df[!is.na(df$ret_fwd_252), ]
pdf <- pdata.frame(df, index = c('symbol','Date'))
form <- as.formula('ret_fwd_252 ~ lag(ret_fwd_252, 1:2) + ev_ebitda + ebitda_margin + inv_dummy + log_size')
gmm_mod <- pgmm(form, data=pdf, effect='individual', model='twosteps', transformation='ld', collapse=TRUE)
vc <- tryCatch({ vcovHC(gmm_mod, type='HC1') }, error=function(e) NULL)
coef_est <- coef(gmm_mod)
se <- if(!is.null(vc)) sqrt(diag(vc)) else rep(NA, length(coef_est))
res_tbl <- data.frame(term=names(coef_est), estimate=coef_est, std_error=se)
write.csv(res_tbl, outfile, row.names=FALSE)
cat('Wrote', outfile, '\n')
