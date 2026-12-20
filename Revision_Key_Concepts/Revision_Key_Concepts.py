# =====================================================================
# Quantitative Research -- Revision: Key Concepts of the Course
# Author:  Prof. Dr. Christoph Weisser
#
# Reproduces every number shown on the revision slides. Run it from the
# folder Revision_Key_Concepts:
#     python3 Revision_Key_Concepts.py
# Nothing is written to disk; all numbers are printed. The figures are
# drawn by make_figures.py.
# Sections follow the sections of the slide deck (key-idea slides first,
# then the quick check at the end of each section):
#   1  Python essentials   (code examples, quick check)
#   2  Describing data     (processing times, body heights, quick check)
#   3  Inference           (cafe waiting times, quick check)
#   4  Regression          (online shop, Advertising data, quick check)
#   5  Classification      (Default data from Part 5, quick check)
#   6  Wrap-up             (no new numbers)
# =====================================================================
import math
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

DATA = Path(__file__).resolve().parent.parent / "data"
warnings.filterwarnings("ignore", message="omni_normtest")   # n = 5 in the online shop


def header(title):
    print("\n" + "=" * 70 + "\n" + title + "\n" + "=" * 70)


def course_quantile(x, p):
    """Course rule x_p = x_(ceil(n*p)), identical to method="inverted_cdf"."""
    xs = np.sort(np.asarray(x))
    pos = max(1, math.ceil(round(len(xs) * p, 9)))
    return xs[pos - 1]


def box_stats(x, k=1.5):
    x = np.asarray(x)
    q1, med, q3 = (course_quantile(x, p) for p in (0.25, 0.5, 0.75))
    lo, hi = q1 - k * (q3 - q1), q3 + k * (q3 - q1)
    inside = x[(x >= lo) & (x <= hi)]
    return dict(q1=q1, med=med, q3=q3, iqr=q3 - q1, lo=lo, hi=hi,
                whislo=inside.min(), whishi=inside.max(),
                outliers=x[(x < lo) | (x > hi)])


# =====================================================================
# 1  Python essentials
# =====================================================================
header("1  Python -- values and containers")
units = 4
price = 2.5
print(units / 2)                         # 2.0
print(price > 3)                         # False
sales = [64, 81, 57]
sales.append(70)
print(sales[0], sales[-1])               # 64 70
prices = {"cone": 2.5, "cup": 3.5}
print(prices["cup"])                     # 3.5

header("1  Python -- loops, decisions, functions")
total = 0
for x in [3, 5, 2]:
    total = total + x
print(total)                             # 10
temp = 24
if temp > 25:
    print("hot")
elif temp > 15:
    print("mild")                        # mild
else:
    print("cold")


def tip(amount, rate=0.1):
    return amount * rate


print(tip(50), tip(50, 0.2))             # 5.0 10.0

header("1  Python -- pandas")
df = pd.DataFrame({"shop": ["North", "South", "West", "East"],
                   "sales": [120, 90, 150, 100]})
print(df)
print(df["sales"].mean())                # 115.0
big = df[df["sales"] > 100]
print(len(big), big["sales"].mean())     # 2 135.0

header("1  Python -- quick check")
print(7 / 2)                             # 3.5
x = [120, 95, 140]
print(x[1] + x[-1])                      # 235
t = (8, 18)
try:
    t[1] = 20
except TypeError as err:
    print("TypeError:", err)             # a tuple cannot be changed
d = {"cup": 3.5}
d["tub"] = 6.5
print(len(d))                            # 2
branches = pd.DataFrame({"visitors": [120, 95, 140, 110], "staff": [4, 3, 6, 5]})
print(branches[branches["staff"] >= 5])  # keeps staff 6 and 5

# =====================================================================
# 2  Describing data
# =====================================================================
header("2  Processing times: robust vs. sensitive measures, two rules")
proc = np.array([6, 3, 22, 4, 8, 2, 9, 5, 4, 7])
n = len(proc)
print("sorted:", np.sort(proc), " n =", n, " sum =", proc.sum())
print(f"mean = {proc.mean():.4f}, course median = {course_quantile(proc, 0.5)}, "
      f"np.median = {np.median(proc)}")                             # 7, 5, 5.5
for p in (0.25, 0.5, 0.75):
    print(f"p = {p}: n*p = {n * p:.2f} -> position {math.ceil(round(n * p, 9))} "
          f"-> {course_quantile(proc, p)}")                         # 4, 5, 8
bp = box_stats(proc)
print("IQR =", bp["iqr"], " fences:", bp["lo"], bp["hi"], " outliers:", bp["outliers"])
print("range R =", np.ptp(proc))                                   # 20
print("sum of squared deviations =", ((proc - proc.mean())**2).sum())  # 294
print(f"s^2 = {proc.var(ddof=1):.4f}, s = {proc.std(ddof=1):.4f}")   # 32.6667, 5.7155
print(f"mean without the outlier 22: {np.sort(proc)[:-1].mean():.4f}")  # 5.3333

header("2  Body heights: ECDF, histogram, boxplot")
heights = np.array([164, 162, 168, 198, 166, 166, 192, 160, 151, 175,
                    180, 160, 168, 175, 168])
print("sorted:", np.sort(heights))
print(f"F(166) = {np.mean(heights <= 166):.4f} < 0.5, "
      f"F(168) = {np.mean(heights <= 168):.4f} >= 0.5  ->  median 168")
h = np.sum((heights > 160) & (heights <= 170))
print(f"class (160,170]: {h}/15, density = {h / 15 / 10:.4f}")      # 7/15, 0.0467
print("boxplot:", box_stats(heights))       # Q1 162, median 168, Q3 175, fences 142.5/194.5

header("2  Describing data -- quick check")
print("n = 15: Q1 position = ceil(15*0.25) =", math.ceil(15 * 0.25))  # 4
print("upper fence with Q1 = 4, Q3 = 8:", 8 + 1.5 * (8 - 4))          # 14

# =====================================================================
# 3  Statistical inference
# =====================================================================
header("3  Cafe waiting times (running example)")
n, xbar, s = 16, 4.2, 1.2
se = s / math.sqrt(n)
t15 = stats.t.ppf(0.975, n - 1)
print(f"z_0.975 = {stats.norm.ppf(0.975):.4f}")                      # 1.96
print(f"SE = {se:.4f}, t_0.975;15 = {t15:.4f}")                      # 0.3, 2.1314
print(f"CI 95%: [{xbar - t15 * se:.4f}; {xbar + t15 * se:.4f}]")      # [3.56; 4.84]
T = (xbar - 5) / se
print(f"H0: mu = 5: T = {T:.4f}, p = {2 * stats.t.sf(abs(T), n - 1):.4f}")  # -2.667, 0.0176

header("3  Inference -- quick check")
print("SE with n = 25, s = 5:", 5 / math.sqrt(25))                   # 1.0
t24 = stats.t.ppf(0.975, 24)
print(f"CI with xbar = 42, SE = 1, df = 24: [{42 - t24:.2f}; {42 + t24:.2f}]")  # [39.94; 44.06]
print("length ratio for 4n vs n:", 1 / math.sqrt(4))                # 0.5

# =====================================================================
# 4  Regression
# =====================================================================
header("4  Online shop (Part 4 running exercise)")
shop = pd.DataFrame({"advertising": [1, 2, 3, 4, 5],
                     "revenue": [21, 26, 24, 30, 29]})
x, y = shop["advertising"], shop["revenue"]
Sxx = ((x - x.mean())**2).sum()
Syy = ((y - y.mean())**2).sum()
Sxy = ((x - x.mean()) * (y - y.mean())).sum()
b1 = Sxy / Sxx
b0 = y.mean() - b1 * x.mean()
res = y - (b0 + b1 * x)
print(f"xbar = {x.mean()}, ybar = {y.mean()}, Sxx = {Sxx}, Syy = {Syy}, Sxy = {Sxy}")
print(f"r = {Sxy / math.sqrt(Sxx * Syy):.4f}")                       # 0.8607
print(f"b1 = {b1}, b0 = {b0}, residuals = {res.tolist()}")           # 2, 20, month 4: +2
ESS, RSS = b1 * Sxy, (res**2).sum()
print(f"TSS = {Syy}, ESS = {ESS}, RSS = {RSS}, R^2 = {ESS / Syy:.4f}")  # 54, 40, 14, 0.7407
reg = smf.ols("revenue ~ advertising", data=shop).fit()
print(reg.summary().tables[1])                                       # SE 0.683, t 2.928, p 0.061
print(f"t_0.975;3 = {stats.t.ppf(0.975, 3):.4f}")                    # 3.1824

header("4  Advertising data (Part 4): confounding")
ad = pd.read_csv(DATA / "Advertising.csv", index_col=0)
simple = smf.ols("sales ~ newspaper", data=ad).fit()
multiple = smf.ols("sales ~ TV + radio + newspaper", data=ad).fit()
print(f"newspaper alone:        {simple.params['newspaper']:.4f}, "
      f"p = {simple.pvalues['newspaper']:.4f}")                       # 0.0547, 0.001
print(f"with TV and radio:      {multiple.params['newspaper']:.4f}, "
      f"p = {multiple.pvalues['newspaper']:.4f}")                     # -0.0010, 0.86
print(f"corr(radio, newspaper) = {ad['radio'].corr(ad['newspaper']):.4f}")  # 0.354

header("4  Regression -- quick check")
print("bike rental line yhat = 11 + 1.5 x: yhat(4) =", 11 + 1.5 * 4,
      " residual =", 15 - (11 + 1.5 * 4))                            # 17, -2
print("R^2 for r = 0.9:", round(0.9**2, 2))                         # 0.81

# =====================================================================
# 5  Classification
# =====================================================================
header("5  Default data (numbers from Part 5)")
tab = pd.DataFrame({"no": [6850, 2817], "yes": [206, 127]},
                   index=["non-student", "student"])
n = tab.values.sum()
p_def, p_stu, p_both = tab["yes"].sum() / n, tab.loc["student"].sum() / n, 127 / n
print(tab)
print(f"P(default | student) = {127 / 2944:.4f}")                    # 0.0431
print(f"P(student | default) = {127 / 333:.4f}")                     # 0.3814
print(f"independence: {p_def:.4f} * {p_stu:.4f} = {p_def * p_stu:.4f} "
      f"vs P(both) = {p_both:.4f}")                                  # 0.0098 vs 0.0127
eta = -10.65 + 0.0055 * 2000
print(f"balance 2000: eta = {eta:.2f}, p = {math.exp(eta) / (1 + math.exp(eta)):.3f}")  # 0.35, 0.587
TN, FP, FN, TP = 9627, 40, 228, 105
print(f"t = 0.5: accuracy {(TP + TN) / n:.3f}, sensitivity {TP / (TP + FN):.3f}, "
      f"specificity {TN / (TN + FP):.3f}, precision {TP / (TP + FP):.3f}")
print(f"defaulters missed: {FN} of {TP + FN}; always 'no': accuracy {(TN + FP) / n:.3f}")
# The AUC of 0.950 is computed in Part_5_Classification.py (roc_auc_score).

header("5  Classification -- quick check")
print(f"eta = -1: p = {math.exp(-1) / (1 + math.exp(-1)):.4f}")       # 0.2689
print(f"odds ratio e^0.5 = {math.exp(0.5):.4f}")                     # 1.6487
print("always 'no churn' with 10 % churners: accuracy", 900 / 1000)  # 0.9
