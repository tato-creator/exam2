# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: light
#       format_version: '1.5'
#       jupytext_version: 1.16.6
#   kernelspec:
#     display_name: Python 3 (ipykernel)
#     language: python
#     name: python3
# ---

# # Programming in Python
# ## Exam: July 15, 2025
#
#
# You can solve the exercises below by using standard Python 3.12 libraries, NumPy, Matplotlib, Pandas, PyMC.
# You can browse the documentation: [Python](https://docs.python.org/3.12/), [NumPy](https://numpy.org/doc/1.26/index.html), [Matplotlib](https://matplotlib.org/3.10.0/users/index.html), [Pandas](https://pandas.pydata.org/pandas-docs/version/2.2/index.html), [PyMC](https://www.pymc.io/projects/docs/en/stable/api.html).
# You can also look at the [slides](https://homes.di.unimi.it/monga/lucidi2425/pyqb00.pdf) or your code on [GitHub](https://github.com).
#
#
# **The exam is "open book", but it is strictly forbidden to communicate with others or "ask questions" online (i.e., stackoverflow is ok if the answer is already there, but you cannot ask a new question or use ChatGPT and similar products). Suspicious canned answers or plagiarism among student solutions will cause the invalidation of the exam for all the people involved.**
#
# To test examples in docstrings use
#
# ```python
# import doctest
# doctest.testmod()
# ```

# **SOLVE EACH EXERCISE IN ONE OR MORE NOTEBOOK CELLS AFTER THE QUESTION.**

import numpy as np
import pandas as pd  # type: ignore
import matplotlib.pyplot as plt # type: ignore
import pymc as pm   # type: ignore
import arviz as az  # type: ignore

# ### Exercise 1 (max 3 points)
#
# The file [brown_bear_blood.csv](./brown_bear_blood.csv) (Shimozuru, Michito, Nakamura, Shiori, Yamazaki, Jumpei, Matsumoto, Naoya, Inoue-Murayama, Miho, Qi, Huiyuan, Yamanaka, Masami, Nakanishi, Masanao, Yanagawa, Yojiro, Sashika, Mariko, Tsubota, Toshio, & Ito, Hideyuki. *Age estimation based on blood DNA methylation levels in brown bears* https://doi.org/10.5061/dryad.9w0vt4bm0) contains
#
#  - Bear ID
#  - Birth date. It was assumed that all bears were born on February 1.
#  - Date of the blood sampling.
#  - Ages were determined at the time of blood sampling
#  - Sex, F: female, M: male.
#  - Growth environment (i.e., captive or wild).
#  - Values of the methylation levels of the samples. As PCR for each sample was conducted in duplicate, the average  value was taken as the methylation level for each sample. 
#
# Load the data in a Pandas dataframe. Be sure the columns with dates have the correct dtype (`datetime64[ns]`) and the dates are parsed correctly (the birth date is always on February 1).
df = pd.read_csv("brown_bear_blood.csv", parse_dates=["birth", "sampling_date"])

pass

# ### Exercise 2 (max 2 points)
#
# Add a column `age_days` with the exact number of days between `birth` and `sampling_date`. The column should have dtype `int64`.
#
df["age_days"] = (df["sampling_date"] - df["birth"]).dt.days
df["age_days"] = df["age_days"].astype("int64")

pass

# ### Exercise 3 (max 5 points)
#
# Define a function `date_from_sample_id` that takes a string beginning with six digits and returns three numbers: the year after 2000 correspondig to the first two digits, the month corresponding to the next two digits, and the day corresponding to the last two digits. For example, if the string is "201101 Daichi" the result should be three numbers 2020, 11, 01. 
#
# To get the full marks, you should declare correctly the type hints and add a test within a doctest string.
from typing import Tuple

def date_from_sample_id(s: str) -> Tuple[int, int, int]:
    """
    Extract date from sample id string.

    >>> date_from_sample_id("201101 Daichi")
    (2020, 11, 1)
    """
    digits = s[:6]
    year = 2000 + int(digits[:2])
    month = int(digits[2:4])
    day = int(digits[4:6])
    return year, month, day

pass

# +
# You can test your docstrings by uncommenting the following two lines

# import doctest
# doctest.testmod()
# -

# ### Exercise 4 (max 3 points)
#
# Use the function defined in Exercise 3 to check the value in the `sampling_date` function.
dates = df["Bear ID"].apply(date_from_sample_id)
dates = pd.DataFrame(dates.tolist(), columns=["y","m","d"])

df["sampling_from_id"] = pd.to_datetime(dict(year=dates.y, month=dates.m, day=dates.d))

(df["sampling_from_id"] == df["sampling_date"]).all()

pass

# ### Exercise 5 (max 6 points)
#
# Write a function `twentynines` that takes two dates as strings "yyyy-mm-dd" (the first date is always before the second) and computes how many February 29 days (leap days) are within the interval between the two dates. Remember that a year has a February 29 if its number is divisible by 4, with the exception of secular years, that are leap only when divisible by 400. For example, within the dates "2002-02-01" and "2005-12-31" there is only one leap day.  
def is_leap(year: int) -> bool:
    return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)

def twentynines(d1: str, d2: str) -> int:
    start = pd.to_datetime(d1)
    end = pd.to_datetime(d2)
    count = 0
    
    for y in range(start.year, end.year + 1):
        if is_leap(y):
            feb29 = pd.Timestamp(f"{y}-02-29")
            if start <= feb29 <= end:
                count += 1
    return count

pass

# ### Exercise 6 (max 5 points)
#
# Plot two histograms, one for males and one for females, with the number of bears sampled in each month of year.
df["month"] = df["sampling_date"].dt.month

males = df[df["Sex"] == "M"]["month"]
females = df[df["Sex"] == "F"]["month"]

plt.figure(figsize=(10,5))
plt.hist(males, bins=12, alpha=0.5, label="Males")
plt.hist(females, bins=12, alpha=0.5, label="Females")
plt.xlabel("Month")
plt.ylabel("Count")
plt.legend()
plt.title("Samples per month by sex")
plt.show()

pass

# ### Exercise 7 (max 5 points)
#
# Make a figure with 4 columns and 4 rows with the scatter plots of all the pairs of the four methylation levels `SLC12A5`,`POU4F2`,`VGF`,`SCGN` (i.e., `VGF` vs. `SCGN`, ecc.). Color the points of the scatterplot according to the `environment`.
vars_ = ["SLC12A5", "POU4F2", "VGF", "SCGN"]
env_colors = df["environment"].map({"wild": "blue", "captive": "red"})

fig, axes = plt.subplots(4, 4, figsize=(12, 12))

for i in range(4):
    for j in range(4):
        axes[i,j].scatter(df[vars_[j]], df[vars_[i]], c=env_colors, alpha=0.6)
        axes[i,j].set_xlabel(vars_[j])
        axes[i,j].set_ylabel(vars_[i])
        axes[i,j].set_title(f"{vars_[i]} vs {vars_[j]}")

plt.tight_layout()
plt.show()

pass

# ### Exercise 8 (max 4 points)
#
# Consider this statistical model:
#
# - a parameter $\alpha$ is normally distributed with $\mu = 0$ and $\sigma = 2$ 
# - a parameter $\beta$ is normally distributed with $\mu = 1$ and $\sigma = 2$ 
# - a parameter $\gamma$ is exponentially distributed with $\lambda = 1$
# - the observed `VGF` is normally distributed with standard deviation $\gamma$ and a mean given by $\alpha + \beta \cdot M$ (where $M$ is the correspondig value of `age_days`).
#
# Code this model with pymc, sample the model, and plot the summary of the resulting estimation by using `az.plot_posterior`. 
#
#
#
M = df["age_days"].values
Y = df["VGF"].values

with pm.Model() as model:
    
    alpha = pm.Normal("alpha", mu=0, sigma=2)
    beta  = pm.Normal("beta", mu=1, sigma=2)
    gamma = pm.Exponential("gamma", lam=1)
    
    mu = alpha + beta * M
    
    vgf_obs = pm.Normal("vgf_obs", mu=mu, sigma=gamma, observed=Y)
    
    trace = pm.sample(2000, tune=1000, chains=2, target_accept=0.9)
  
az.plot_posterior(trace)
plt.show()

pass
