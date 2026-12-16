# Portfolio Risk Analytics & VaR Reduction

A Python framework for measuring portfolio market risk, attributing risk to individual assets, and optimizing trades to reduce historical Value at Risk (VaR) by a specified amount while minimizing portfolio turnover.

## Project Overview

This project develops a portfolio risk analysis and optimization framework using historical market data and portfolio exposures.

It follows three main steps:

1. **Measure portfolio risk** using historical and parametric VaR, Expected Shortfall (ES), and volatility.
2. **Attribute portfolio risk** to individual assets to identify which positions contribute most to overall risk.
3. **Optimize portfolio positions** to achieve a target reduction in historical VaR while minimizing the amount traded.

The final optimization implementation also incorporates proportional transaction costs and evaluates the effect of the proposed trades on portfolio risk.

## Key Optimization Result

In the reported 95% historical VaR optimization run(these results are with a fairly standard 1 million dollar gross exposure portfolio):

| Metric | Result |
|---|---:|
| Original VaR | $5,934.83 |
| Target VaR | $4,934.83 |
| New VaR | $4,934.83 |
| Actual VaR reduction | $1,000.00 |
| Gross trading | $61,215.03 |
| Transaction cost | $6.12 |

The optimizer achieved the $1,000 reduction in historical VaR. Gross trading represents the total value of purchases and sales required to reach the target.

*Results are from one optimization run and depend on the input data, portfolio exposures, and model assumptions.*

## Methodology

### 1. Portfolio Risk Metrics

The first part of the project calculates portfolio-level risk measures from historical asset prices and portfolio exposures.

Implemented metrics include:

- **Historical VaR:** Estimates potential portfolio losses using the empirical historical P&L distribution.
- **Parametric VaR:** Estimates VaR using a distributional assumption and portfolio volatility.
- **Expected Shortfall (ES):** Measures the average loss beyond the VaR threshold.
- **Volatility:** Measures the variability of portfolio returns.
- **Diversification Benefit:** Compares the sum of standalone asset risk measures with the corresponding portfolio-level risk.

These measures provide an overview of portfolio risk and establish the baseline used in the subsequent analysis.

### 2. Risk Attribution

The second part examines how individual assets contribute to portfolio risk.

The analysis includes:

- Standalone VaR and ES for individual assets.
- Component VaR and ES contributions.
- Comparison of individual asset risk contributions against portfolio-level risk.
- Diversification benefit from combining assets into a portfolio.
- Sensitivity analysis of ES attribution across different percentile bands.

The ES sensitivity analysis tests whether the same assets consistently drive portfolio tail risk when the range of observations around the tail threshold changes. This helps assess the stability of the attribution results.

### 3. Historical VaR Optimization

The final part of the project optimizes portfolio position changes to achieve a specified reduction in historical VaR.

The optimization problem is:

\[
\min \sum_i (buy_i + sell_i)
\]

Subject to:

\[
VaR_{\text{new}} \leq VaR_{\text{original}} - k
\]

Where:

- \(buy_i\) is the purchase amount for asset \(i\).
- \(sell_i\) is the sale amount for asset \(i\).
- \(k\) is the requested VaR reduction.
- \(VaR_{\text{original}}\) is the portfolio's initial historical VaR.
- \(VaR_{\text{new}}\) is the historical VaR after the proposed trades.

The objective minimizes **gross trading**, defined as total purchases plus total sales. This seeks to achieve the required reduction with the least amount of trading.

#### Implementation

The optimization is implemented using `scipy.optimize.minimize` with the Sequential Least Squares Programming (SLSQP) algorithm.

To improve efficiency, historical asset returns are calculated once before optimization. These returns are then reused to evaluate the P&L and historical VaR of different candidate portfolios.

The optimizer uses separate nonnegative buy and sell variables for each asset. This allows it to determine both the direction and magnitude of each proposed trade.

**Current model assumptions:**

- No restrictions on individual position sizes.
- No gross or net exposure limits.
- Short positions are permitted, meaning sales can exceed existing holdings.
- No asset-specific liquidity or trading constraints.

The resulting trades should therefore be interpreted as mathematically optimal under the model's current assumptions, rather than necessarily executable trades.

### 4. Transaction Costs

The optimization can also account for proportional transaction costs.

Transaction costs are calculated as:

\[
TC = c \sum_i (buy_i + sell_i)
\]

Where \(c\) is the transaction cost rate.

The current implementation applies a uniform transaction cost rate across all assets. Costs are calculated after the optimizer determines the trades.

Because the same rate applies to every asset, transaction costs do not change the minimum-turnover solution. They simply scale the resulting objective value. Asset-specific transaction costs could change the optimal trade allocation.

## Repository Structure

```text
Portfolio-Risk-Analytics/
├── src/
│   └── project3/
│       ├── __init__.py
│       ├── data_loader.py
│       ├── metrics.py
│       └── var_reduction.py
├── notebooks/
│   ├── Portfolio Risk Analysis.ipynb
│   ├── Risk Attribution.ipynb
│   └── VaR Optimization.ipynb
├── data/                  # Historical price data (not tracked)
├── .gitignore
├── requirements.txt
└── README.md
```

### Main Modules

| Module | Purpose |
|---|---|
| `data_loader.py` | Loads and prepares historical price data. |
| `metrics.py` | Calculates portfolio returns, P&L, VaR, ES, volatility, and risk contributions. |
| `var_reduction.py` | Implements the VaR reduction optimization and transaction cost calculations. |

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd Portfolio-Risk-Analytics
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

**Windows:**

```bash
venv\Scripts\activate
```

**macOS / Linux:**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install -e .
```

The editable installation makes the `project3` package available to the notebooks.

## Data

Historical price data is stored locally in the `data/` directory and is not included in the repository.

To reproduce the analysis, obtain the historical price data used by the project and place it in the expected data directory.

- Data source: yfinance
- Assets: found in notebooks 
- Historical period: found in notebooks 
- Portfolio exposures: found in notebooks 

Ensure that the data contains the assets required by the portfolio and that the date index and price columns are consistent with the project's data-loading functions.

## Running the Project

Launch Jupyter:

```bash
jupyter notebook
```

Run the notebooks in the following order:

1. **Portfolio Risk Analysis** — Calculates portfolio-level risk metrics.
2. **Risk Attribution** — Examines standalone and component risk contributions.
3. **VaR Optimization** — Optimizes trades to achieve the requested historical VaR reduction.

## Example Usage

The optimization function can be imported directly from the package:

```python
from project3.var_reduction import optimize_var_reduction

result = optimize_var_reduction(
    prices,
    exposures,
    k=1000,
    confidence=0.95
)

print(result["trades"])

print("Original VaR:", result["original_var"])
print("Target VaR:", result["target_var"])
print("New VaR:", result["new_var"])
print("Success:", result["success"])
```

The returned result includes the proposed trades and relevant optimization metrics.

Always check the optimizer's success status and independently verify that the resulting VaR satisfies the target:

```python
result["success"] and result["new_var"] <= result["target_var"]
```

A successful solver status alone should not be treated as proof that the target was achieved.

## Limitations

The current implementation has several limitations:

- **Nonsmooth optimization constraint:** Historical VaR is an order statistic of the historical loss distribution. Its dependence on portfolio positions is generally nonsmooth, which can make gradient-based optimization challenging.
- **Solver limitations:** SLSQP uses numerical approximations to gradients and may converge to a local solution, stop early, or fail to find a feasible solution.
- **No trading constraints:** The optimizer currently permits short positions and does not impose limits on individual positions or total portfolio exposure.
- **Simplified transaction costs:** A uniform proportional cost does not capture differences in spreads, liquidity, or market impact across assets.
- **Historical dependence:** A reduction in historical VaR does not guarantee a corresponding reduction in future portfolio risk.

## Next Steps

Potential extensions include:

1. **CVaR-based optimization:** Reformulate the problem as Expected Shortfall minimization using the Rockafellar–Uryasev formulation. This produces a convex optimization problem that avoids directly optimizing the nonsmooth historical VaR constraint.
2. **Asset-specific transaction costs:** Incorporate different cost rates for each asset to better reflect trading conditions.
3. **Portfolio constraints:** Introduce position limits, no-short-selling restrictions, and gross or net exposure constraints.
4. **Post-optimization validation:** Add more robust checks for feasibility, convergence, and whether the final portfolio actually achieves the requested VaR reduction.
5. **Method comparison:** Compare the current SLSQP VaR optimization against a CVaR-based approach(or with other methods in general)

## Technologies

- Python
- pandas
- NumPy
- SciPy
- Matplotlib
- Seaborn
- Jupyter Notebook

---

**Project focus:** Measure portfolio risk, understand its sources, and optimize position changes to reduce risk with minimal trading costs