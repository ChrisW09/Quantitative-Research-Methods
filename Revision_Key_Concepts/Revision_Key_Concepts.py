# =====================================================================
# Quantitative Research -- Revision: Key Concepts of the Course
# Author:  Prof. Dr. Christoph Weisser
#
# Reproduces every number shown on the revision slides. Run it from the
# folder Revision_Key_Concepts:
#     python3 Revision_Key_Concepts.py
# Nothing is written to disk; all numbers are printed. The figures are
# drawn by make_figures.py.
# Sections follow the sections of the slide deck:
#   1  Python essentials   (code examples and the Python exercise)
#   2  Describing data     (shoe sizes, Four A, body heights; exercise:
#                           processing times)
#   3  Inference           (cafe waiting times; exercises: e-scooter range,
#                           bottling plant)
#   4  Regression          (online shop; exercises: bike rental)
#   5  Classification      (Default data from Part 5; exercise: churn)
#   6  Wrap-up             (no new numbers)
# =====================================================================
import math
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore", category=UserWarning)   # small-n normality tests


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
header("1  Python essentials -- slide examples")
price = 2.5
units = 4
shop = "Centre"
print(type(units))                       # <class 'int'>
print(units / 2)                         # 2.0
print(units ** 2)                        # 16
print(price > 3)                         # False
print(f"{shop}: {units * price} EUR")    # Centre: 10.0 EUR

sales = [64, 81, 57]
sales.append(70)
print(sales[1], sales[-1], len(sales))   # 81 70 4
prices = {"cone": 2.5, "cup": 3.5}
prices["tub"] = 6.5
print(prices["cup"], len(prices))        # 3.5 3

total = 0
for x in [3, 5, 2]:
    total = total + x
print(total)                             # 10
temp = 24
if temp > 25:
    print("hot")
elif temp > 15:
    print("mild")
else:
    print("cold")


def tip(amount, rate=0.1):
    return amount * rate


print(tip(50), tip(50, 0.2))             # 5.0 10.0

df = pd.DataFrame({"shop": ["North", "South", "West", "East"],
                   "sales": [120, 90, 150, 100]})
print(df.shape)                          # (4, 2)
print(df["sales"].mean())                # 115.0
print(df["sales"].max())                 # 150
big = df[df["sales"] > 100]
print(len(big))                          # 2
print(big["sales"].mean())               # 135.0

header("1  Python exercise")
# a)
x = 7 / 2
print(x, type(x))                        # 3.5 <class 'float'>
# b)
visitors = [120, 95, 140, 110]
visitors.append(130)
print(visitors[1] + visitors[-1])        # 225
# c) tuple is immutable
hours_list = [8, 18]
hours_tuple = (8, 18)
hours_list[1] = 20
try:
    hours_tuple[1] = 20
except TypeError as err:
    print("line B:", type(err).__name__, "-", err)
# d)
stock = {"apple": 30, "pear": 12}
stock["plum"] = 8
stock["apple"] = stock["apple"] - 10
print(stock["apple"], len(stock))        # 20 3
# e)
total = 0
for v in [4, 6, 5]:
    total = total + v
print(total / 3)                         # 5.0
# f)
branches = pd.DataFrame({"branch": ["North", "South", "West", "East"],
                         "visitors": [120, 95, 140, 110],
                         "staff": [4, 3, 6, 5]})
print(branches)
print(branches[branches["staff"] >= 5]["visitors"].mean())   # 125.0

# =====================================================================
# 2  Describing data
# =====================================================================
header("2  Describing data -- shoe sizes (Parts 1 and 2)")
shoe = np.array([40, 39, 38, 41, 46, 39, 39, 38, 37, 40, 39])
print("sorted:", np.sort(shoe), "sum", shoe.sum(), "n", len(shoe))
print(f"mean = {shoe.mean():.4f}")                                # 39.6364
for p in (0.25, 0.5, 0.75):
    print(f"p = {p}: n*p = {len(shoe) * p:.2f} -> x_p = {course_quantile(shoe, p)}")
print("mode:", pd.Series(shoe).mode().tolist())
print("range:", np.ptp(shoe), " IQR:", course_quantile(shoe, .75) - course_quantile(shoe, .25))
print("np.quantile inverted_cdf:", np.quantile(shoe, [.25, .5, .75], method="inverted_cdf"))

header("2  Four A (Part 1): variance, standard deviation, CV")
four_a = np.array([34, 37, 40, 41])
dev = four_a - four_a.mean()
print("mean", four_a.mean(), "deviations", dev, "squares", dev**2, "sum", (dev**2).sum())
s2 = four_a.var(ddof=1)
s = four_a.std(ddof=1)
print(f"s^2 = {s2:.4f}, s = {s:.4f}, v = {s / four_a.mean():.4f}")   # 10, 3.1623, 0.0832

header("2  Body heights (Part 2): ECDF, histogram, boxplot")
heights = np.array([164, 162, 168, 198, 166, 166, 192, 160, 151, 175,
                    180, 160, 168, 175, 168])
print("sorted:", np.sort(heights), "n", len(heights), "sum", heights.sum())
print(f"F(180) = {np.mean(heights <= 180):.4f}  ({np.sum(heights <= 180)}/15)")
print(f"median from the ECDF: F(166) = {np.mean(heights <= 166):.4f} < 0.5, "
      f"F(168) = {np.mean(heights <= 168):.4f} >= 0.5  ->  x~ = 168")
print(f"share in (160, 175] = F(175) - F(160) = {np.mean(heights <= 175):.4f} - "
      f"{np.mean(heights <= 160):.4f} = {np.mean((heights > 160) & (heights <= 175)):.4f}")
edges = np.arange(150, 201, 10)
counts = [np.sum((heights >= 150) & (heights <= 160))]
counts += [np.sum((heights > a) & (heights <= b)) for a, b in zip(edges[1:-1], edges[2:])]
for (a, b), h in zip(zip(edges[:-1], edges[1:]), counts):
    print(f"class ({a},{b}]: h = {h}, f = {h / 15:.4f}, density = {h / 15 / 10:.4f}")
bs = box_stats(heights)
print("boxplot:", bs)

header("2  Exercise: processing times")
proc = np.array([6, 3, 22, 4, 8, 2, 9, 5, 4, 7])
print("sorted:", np.sort(proc), "sum", proc.sum(), "n", len(proc))
print(f"mean = {proc.mean():.4f}, course median = {course_quantile(proc, 0.5)}, "
      f"np.median = {np.median(proc)}, mode = {pd.Series(proc).mode().tolist()}")
for p in (0.25, 0.5, 0.75):
    print(f"p = {p}: n*p = {len(proc) * p:.2f} -> position {math.ceil(len(proc) * p)} "
          f"-> {course_quantile(proc, p)}")
bp = box_stats(proc)
print("boxplot:", bp)
sq = (proc - proc.mean())**2
print("squared deviations (sorted data):", ((np.sort(proc) - proc.mean())**2), "sum", sq.sum())
print(f"s^2 = {proc.var(ddof=1):.4f}, s = {proc.std(ddof=1):.4f}, "
      f"v = {proc.std(ddof=1) / proc.mean():.4f}")
no_out = np.sort(proc)[:-1]
print(f"without the outlier: mean = {no_out.mean():.4f}, course median = "
      f"{course_quantile(no_out, 0.5)}")

# =====================================================================
# 3  Statistical inference
# =====================================================================
header("3  Quantiles used on the slides")
for p in (0.95, 0.975, 0.995):
    print(f"z_{p} = {stats.norm.ppf(p):.4f}")
for p, df_ in ((0.975, 15), (0.975, 24), (0.995, 24), (0.975, 63), (0.995, 63),
               (0.975, 3)):
    print(f"t_{p};{df_} = {stats.t.ppf(p, df_):.4f}")

header("3  Cafe waiting times (running example)")
n, xbar, s = 16, 4.2, 1.2
se = s / math.sqrt(n)
t = stats.t.ppf(0.975, n - 1)
e = t * se
print(f"SE = {se:.4f}, t = {t:.4f}, e = {e:.4f}, CI = [{xbar - e:.4f}; {xbar + e:.4f}]")
z = stats.norm.ppf(0.975)
print(f"(sigma = 1.2 known: e = {z * se:.4f}, CI = [{xbar - z * se:.4f}; {xbar + z * se:.4f}])")
for e_target in (0.5, 0.25):
    n_req = (1.96 * 1.2 / e_target) ** 2
    print(f"sample size for e = {e_target}: (1.96*1.2/{e_target})^2 = {n_req:.4f} -> {math.ceil(n_req)}")
mu0 = 5
T = (xbar - mu0) / se
p_val = 2 * stats.t.sf(abs(T), n - 1)
print(f"T = {T:.4f}, |T| vs {t:.4f}, p = {p_val:.4f}, p/2 = {p_val / 2:.4f}")
print(f"acceptance region for xbar: [{mu0 - e:.4f}; {mu0 + e:.4f}]")
print(f"decision at alpha = 0.01: t_0.995;15 = {stats.t.ppf(0.995, 15):.4f}")

header("3  Exercise A: e-scooter range")
n, xbar, s = 25, 42, 5
se = s / math.sqrt(n)
t95, t99 = stats.t.ppf(0.975, 24), stats.t.ppf(0.995, 24)
print(f"SE = {se}, 95%: e = {t95 * se:.4f} -> [{xbar - t95 * se:.4f}; {xbar + t95 * se:.4f}]")
print(f"99%: e = {t99 * se:.4f} -> [{xbar - t99 * se:.4f}; {xbar + t99 * se:.4f}]")
n_req = (1.96 * 5 / 1) ** 2
print(f"sample size: (1.96*5/1)^2 = {n_req:.4f} -> {math.ceil(n_req)}")
print(f"45 km: T = {(xbar - 45) / se:.4f}")

header("3  Exercise B: bottling plant")
n, xbar, s, mu0 = 64, 330.6, 2.0, 330
se = s / math.sqrt(n)
T = (xbar - mu0) / se
p_val = 2 * stats.t.sf(abs(T), n - 1)
print(f"SE = {se}, T = {T:.4f}, t_0.975;63 = {stats.t.ppf(0.975, 63):.4f}, "
      f"t_0.995;63 = {stats.t.ppf(0.995, 63):.4f}, p = {p_val:.4f}")
print(f"CI 95%: [{xbar - stats.t.ppf(0.975, 63) * se:.4f}; {xbar + stats.t.ppf(0.975, 63) * se:.4f}]")
se16 = s / math.sqrt(16)
T16 = (xbar - mu0) / se16
print(f"n = 16: SE = {se16}, T = {T16:.4f}, t_0.975;15 = {stats.t.ppf(0.975, 15):.4f}, "
      f"p = {2 * stats.t.sf(abs(T16), 15):.4f}")
print("Python lines on the solution slide:")
print(round(stats.t.ppf(0.975, df=63), 4))
print(round(2 * stats.t.sf(2.4, df=63), 4))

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
r = Sxy / math.sqrt(Sxx * Syy)
b1 = Sxy / Sxx
b0 = y.mean() - b1 * x.mean()
yhat = b0 + b1 * x
res = y - yhat
RSS = (res**2).sum()
ESS = ((yhat - y.mean())**2).sum()
print(f"xbar = {x.mean()}, ybar = {y.mean()}, Sxx = {Sxx}, Syy = {Syy}, Sxy = {Sxy}")
print(f"s_xy = {Sxy / 4}, r = {r:.4f}, b1 = {b1}, b0 = {b0}")
print("fitted:", yhat.tolist(), "residuals:", res.tolist())
print(f"TSS = {Syy}, ESS = {ESS} (= b1*Sxy = {b1 * Sxy}), RSS = {RSS}, R^2 = {ESS / Syy:.4f}, "
      f"r^2 = {r**2:.4f}")
print(f"prediction x = 3.5: {b0 + b1 * 3.5}")
sig = math.sqrt(RSS / 3)
se_b1 = sig / math.sqrt(Sxx)
T = b1 / se_b1
print(f"sigma-hat = {sig:.4f}, SE(b1) = {se_b1:.4f}, T = {T:.4f}, "
      f"t_0.975;3 = {stats.t.ppf(0.975, 3):.4f}, p = {2 * stats.t.sf(T, 3):.4f}")
ci = (b1 - stats.t.ppf(0.975, 3) * se_b1, b1 + stats.t.ppf(0.975, 3) * se_b1)
print(f"CI 95% for b1: [{ci[0]:.4f}; {ci[1]:.4f}]")
reg = smf.ols("revenue ~ advertising", data=shop).fit()
print(reg.summary())
print("sigma-hat:", np.sqrt(reg.scale))

header("4  Exercise: bike rental")
bike = pd.DataFrame({"sunshine": [2, 4, 6, 8, 10],
                     "rentals": [16, 15, 19, 23, 27]})
x, y = bike["sunshine"], bike["rentals"]
Sxx = ((x - x.mean())**2).sum()
Syy = ((y - y.mean())**2).sum()
Sxy = ((x - x.mean()) * (y - y.mean())).sum()
r = Sxy / math.sqrt(Sxx * Syy)
b1 = Sxy / Sxx
b0 = y.mean() - b1 * x.mean()
yhat = b0 + b1 * x
res = y - yhat
RSS = (res**2).sum()
ESS = b1 * Sxy
print(f"xbar = {x.mean()}, ybar = {y.mean()}, Sxx = {Sxx}, Syy = {Syy}, Sxy = {Sxy}")
print(f"r = {r:.4f}, sqrt(Sxx*Syy) = {math.sqrt(Sxx * Syy):.4f}")
print(f"b1 = {b1}, b0 = {b0}")
print("fitted:", yhat.tolist(), "residuals:", res.tolist())
print(f"ESS = {ESS}, RSS = {RSS}, TSS = {Syy}, R^2 = {ESS / Syy:.4f}, r^2 = {r**2:.4f}, "
      f"1 - RSS/TSS = {1 - RSS / Syy:.4f}")
print(f"prediction x = 5: {b0 + b1 * 5}; residual day 2 (x=4, y=15): {15 - (b0 + b1 * 4)}")
sig = math.sqrt(RSS / 3)
se_b1 = sig / math.sqrt(Sxx)
T = b1 / se_b1
t3 = stats.t.ppf(0.975, 3)
print(f"sigma-hat = sqrt({RSS}/3) = {sig:.4f}, sqrt(Sxx) = {math.sqrt(Sxx):.4f}, "
      f"SE(b1) = {se_b1:.4f}")
print(f"T = {T:.4f}, t_0.975;3 = {t3:.4f}, p = {2 * stats.t.sf(T, 3):.4f}")
print(f"CI: e = {t3 * se_b1:.4f}, [{b1 - t3 * se_b1:.4f}; {b1 + t3 * se_b1:.4f}]")
regb = smf.ols("rentals ~ sunshine", data=bike).fit()
print(regb.params.round(4).to_dict(), regb.bse.round(4).to_dict(),
      regb.tvalues.round(4).to_dict(), regb.pvalues.round(4).to_dict())
print(regb.conf_int().round(4))

# =====================================================================
# 5  Classification
# =====================================================================
header("5  Default data (numbers from Part 5)")
tab = pd.DataFrame({"no": [6850, 2817], "yes": [206, 127]},
                   index=["non-student", "student"])
n = tab.values.sum()
print(tab, "\nn =", n)
p_def = tab["yes"].sum() / n
p_stu = tab.loc["student"].sum() / n
p_joint = tab.loc["student", "yes"] / n
print(f"P(default) = {p_def:.4f}, P(student) = {p_stu:.4f}, P(both) = {p_joint:.4f}")
print(f"P(default | student) = {127 / 2944:.4f}, P(default | non-student) = {206 / 7056:.4f}")
print(f"P(student | default) = {127 / 333:.4f}")
print(f"independence check: {p_def:.4f} * {p_stu:.4f} = {p_def * p_stu:.4f}")
for bal in (1000, 1500, 2000, 2500):
    eta = -10.65 + 0.0055 * bal
    print(f"balance {bal}: eta = {eta:.3f}, p = {math.exp(eta) / (1 + math.exp(eta)):.3f}")
print(f"odds ratio per 1000 $: e^5.5 = {math.exp(5.5):.1f}")
print(f"p = 0.8: odds = {0.8 / 0.2:.1f}, log-odds = {math.log(0.8 / 0.2):.3f}")
TN, FP, FN, TP = 9627, 40, 228, 105
print(f"defaulters: TP + FN = {TP + FN}, missed (FN) = {FN}")
print(f"t = 0.5: accuracy {(TP + TN) / 10000:.3f}, sensitivity {TP / (TP + FN):.3f}, "
      f"specificity {TN / (TN + FP):.3f}, precision {TP / (TP + FP):.3f}")
print(f"always 'no': accuracy {9667 / 10000:.4f}")

header("5  Exercise: churn")
for c in (2, 4, 6, 7):
    eta = -3 + 0.5 * c
    print(f"complaints {c}: eta = {eta}, odds = {math.exp(eta):.4f}, "
          f"p = {math.exp(eta) / (1 + math.exp(eta)):.4f}")
print(f"odds ratio e^0.5 = {math.exp(0.5):.4f}")
TP, FN, FP, TN = 60, 40, 90, 810
nn = TP + FN + FP + TN
print(f"n = {nn}, accuracy = {(TP + TN) / nn:.4f}, sensitivity = {TP / (TP + FN):.4f}, "
      f"specificity = {TN / (TN + FP):.4f}, precision = {TP / (TP + FP):.4f}")
print(f"always 'no churn': accuracy = {(FP + TN) / nn:.4f}")
