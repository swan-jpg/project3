import numpy as np
from .data_loader import asset_returns, portfolio_pnl
from scipy.stats import norm


class VaR: 
    def __init__(self, prices, exposures, confidence=0.95):
        self.exposures = exposures
        self.confidence = confidence
        self.returns_pct = asset_returns(prices)
        self.pnl = portfolio_pnl(self.returns_pct, exposures)
        
    def parametric_var(self):
        mean = self.pnl.mean(axis=0,skipna=True)
        volatility = self.pnl.std(axis=0,skipna=True)

        percentile = norm.ppf(1 - self.confidence, mean, volatility)
        return -percentile

    def historical_var(self):
        percentile = np.quantile(self.pnl, 
                                 (1-self.confidence), axis = 0)
        return -percentile

    def monte_carlo_var(self, simulations=10000, seed=None):
        mean = self.pnl.mean(axis=0,skipna=True)
        volatility = self.pnl.std(axis=0,skipna=True)

        # older method for randomness that is apparently outdated
        # simulated_pnl = np.random.normal(loc=mean,scale=volatility, size=simulations)

        rng = np.random.default_rng(seed)
        simulated_pnl = rng.normal(loc=mean,
                                   scale=volatility,
                                   size=simulations)
        return -np.quantile(simulated_pnl, 1-self.confidence)

    # Expected shortfall
    def conditional_var(self):
        sorted_pnl = self.pnl.sort_values()
        tail_values = int((1-self.confidence) * (len(sorted_pnl)))

        tail_pnl_avg = sorted_pnl.iloc[:tail_values].mean()
        return -tail_pnl_avg

def max_drawdown(returns, portfolio, start):
    pnl = portfolio_pnl(returns, portfolio).dropna()
    value = start + pnl.cumsum()

    peak = value.cummax().clip(lower=start)
    drawdown_pct = value / peak - 1

    mdd_pct = drawdown_pct.min()
    if mdd_pct == 0: 
        return {"mdd_pct": 0.0, 
                "mdd_dollars": 0.0, 
                "peak_date": None,
                "trough_date": None, 
                "duration_days": 0
                }

    trough_date = drawdown_pct.idxmin()
    peak_value = peak.loc[trough_date]
    peak_date = value.loc[:trough_date].idxmax()

    return {
        "mdd_pct": mdd_pct,
        "mdd_dollars": (value - peak).loc[trough_date],
        "peak_date": peak_date,
        "trough_date": trough_date
    }

if __name__ == "__main__":
    pass


