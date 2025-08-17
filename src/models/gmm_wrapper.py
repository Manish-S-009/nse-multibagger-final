"""Python wrapper that uses rpy2 to call R's plm::pgmm for System-GMM estimation.
This requires R installed and the rpy2 Python package.
"""
import os
import pandas as pd
import numpy as np

def run_pgmm_via_rpy2(features_csv, out_csv):
    try:
        import rpy2.robjects as ro
        from rpy2.robjects import pandas2ri
        pandas2ri.activate()
        r = ro.r
        # install packages if needed (best-effort)
        r('packages <- c("plm","sandwich","lmtest","broom")')
        r('new.packages <- packages[!(packages %in% installed.packages()[,"Package"])]')
        r('if(length(new.packages)) install.packages(new.packages, repos="https://cloud.r-project.org")')
        # read csv
        ro.globalenv['infile'] = features_csv
        ro.globalenv['outfile'] = out_csv
        ro.r('library(plm); library(sandwich); library(lmtest); library(broom); library(readr)')
        ro.r('df <- read_csv(infile, col_types = cols())')
        ro.r('df$Date <- as.Date(df$Date); df$symbol <- as.factor(df$symbol)')
        ro.r('df <- df[!is.na(df$ret_fwd_252), ]')
        ro.r('pdf <- pdata.frame(df, index = c("symbol","Date"))')
        # formula with lagged dependent variable
        ro.r('form <- as.formula("ret_fwd_252 ~ lag(ret_fwd_252, 1:2) + ev_ebitda + ebitda_margin + inv_dummy + log_size")')
        ro.r('gmm_mod <- tryCatch({ pgmm(form, data=pdf, effect="individual", model="twosteps", transformation="ld", collapse=TRUE) }, error=function(e){ print(e); NULL })')
        ro.r('if (is.null(gmm_mod)) { stop("pgmm failed") }')
        ro.r('cov_mat <- tryCatch({ vcovHC(gmm_mod, type="HC1") }, error=function(e){ NULL })')
        ro.r('coef_est <- coef(gmm_mod)')
        ro.r('se <- if(!is.null(cov_mat)) sqrt(diag(cov_mat)) else rep(NA, length(coef_est))')
        ro.r('res_tbl <- data.frame(term=names(coef_est), estimate=coef_est, std_error=se)')
        ro.r('write_csv(res_tbl, outfile)')
        print('Wrote GMM results to', out_csv)
        return True
    except Exception as e:
        print('rpy2 GMM failed:', e)
        return False
