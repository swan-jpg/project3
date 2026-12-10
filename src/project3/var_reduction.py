import numpy as np
import pandas as pd

from scipy.optimize import minimize
from .data_loader import asset_returns, portfolio_pnl


def historical_var_from_returns(returns, exposures, confidence=0.95):
    pnl = portfolio_pnl(returns, exposures)

    return -np.quantile(pnl.dropna(), 1 - confidence)

def objective(x):
    return np.sum(x)

def var_constraint(x, returns, positions, target_var, confidence):
    n = len(positions)

    buys = x[:n]
    sells = x[n:]

    new_positions = positions + buys - sells

    new_var = historical_var_from_returns(
        returns,
        dict(zip(positions.index, new_positions)),
        confidence
    )

    return target_var - new_var


def optimize_var_reduction(
    prices,
    exposures,
    k=100_000,
    confidence=0.95,

):
    # calc historical price and set portfolio as a series
    returns = asset_returns(prices)
    positions = pd.Series(exposures, dtype=float)

    # original var and target
    original_var = historical_var_from_returns(
        returns, positions.to_dict(), confidence
    )

    target_var = original_var - k

    # Initialize decision variables
    n = len(positions)
    x0 = np.zeros(2 * n)

    # constraints defined
    constraints = [{
        "type": "ineq",
        "fun": var_constraint,
        "args": (returns, positions, target_var, confidence)
    }]

    # Set bounds(Buying and selling amounts must be nonnegative)
    bounds = [(0, None)] * (2 * n)

    # optimizer
    result = minimize(
        objective,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"maxiter": 1000, "ftol": 1e-8}
    )

    # Extract proposed trades
    buys = result.x[:n]
    sells = result.x[n:]

    delta = buys - sells
    new_positions = positions + delta

    # calculate resulting VaR
    new_var = historical_var_from_returns(
        returns, new_positions.to_dict(), confidence
    )

    trades = pd.DataFrame({
        "original_position": positions,
        "buy": buys,
        "sell": sells,
        "change": delta,
        "new_position": new_positions
    })

    return {
        "success": result.success,
        "message": result.message,
        "original_var": original_var,
        "target_var": target_var,
        "new_var": new_var,
        "var_reduction": original_var - new_var,
        "turnover": np.abs(delta).sum(),
        "trades": trades,
        "optimizer_result": result
    }



















