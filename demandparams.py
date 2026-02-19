import pandas as pd
import numpy as np
from math import comb
from scipy.stats import hypergeom, norm
import math


# ---- Negative Hypergeometric Helpers ----
def nhypergeom_pmf(x, N, Z, r):
    N, Z, r, x = int(N), int(Z), int(r), int(x)
    if x < r or x > min(r, Z):
        return 0
    return comb(Z, x) * comb(N - Z, r - x) / comb(N, r)

def nhypergeom_mean_var(N, Z, r):
    N, K, r = int(N), int(Z), int(r)
    mean = r / ((N-Z) / N)
    var = (r * K *(N+1)*(N-K-r+1))/((N-K+1)*(N-K+1)*(N-K+2))
    print(var)
    return mean, var


def nhypergeom_quantile(p, mean, variance):

    std = math.sqrt(variance)
    
    return norm.ppf(p, loc=mean, scale=std)





# ---- Hypergeometric Helpers ----
def hypergeo_mean_var(N, K, r):
    N, K, r = int(N), int(K), int(r)
    mean = r * (K / N)
    var = r * (K / N) * (1 - K / N) * (N - r) / (N - 1)
    return mean, var

def hypergeo_quantile(p, N, K, r):
    N, K, r = int(N), int(K), int(r)
    return hypergeom.ppf(p, N, K, r)  # scipy handles floats internally

# ---- Compute stats for each row ----
def compute_stats(df, quantile=0.9):
    results = []
    for _, row in df.iterrows():
        # make sure we cast any numeric columns to int if they exist
        N = int(row.get("N", 0)) if not pd.isna(row.get("N", None)) else 0
        K = int(row.get("K", 0)) if not pd.isna(row.get("K", None)) else 0
        Z = int(row.get("Z", 0)) if not pd.isna(row.get("Z", None)) else 0
        r = int(row.get("r", 0)) if not pd.isna(row.get("r", None)) else 0

        if row["Dist"] == "Negative Hypergeometric":
            mean, var = nhypergeom_mean_var(N, K, r)
            q = nhypergeom_quantile(quantile, mean, var)
        elif row["Dist"] == "Hypergeometric":
            mean, var = hypergeo_mean_var(N, K, r)
            q = hypergeo_quantile(quantile, N, K, r)
        else:
            mean, var, q = None, None, None

        results.append({
            **row,
            "Mean": mean,
            "Variance": var,
            f"{int(quantile*100)}th Percentile": q
        })

    return pd.DataFrame(results)



# ---- Example usage ----
demandparams = pd.read_excel("/Users/jillianmiles/Documents/Academic/Research/Proj 2 - EV Supply Chain/data/DemandParameters.xlsx")


demandparamscomp = compute_stats(demandparams)
print(demandparamscomp)
