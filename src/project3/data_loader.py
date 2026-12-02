import yfinance as yf 
from pathlib import Path

def load_data(Tickers, start, end, path):

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = yf.download(Tickers,
                    start=start,
                    end= end,
                    auto_adjust=True, 
                    interval='1d',
                    progress=True,
    )
    prices = data['Close']
    prices.to_csv(path)
    return prices

def split_portfolio(portfolio):
    long = {}
    short = {}

    for key, value in portfolio.items():
        if value > 0:
            long[key] = value 
        else:
            short[key] = value

    return long, short

def gross_exposure(portfolio):
    gross_exposure = 0 

    for value in portfolio.values():
        gross_exposure += abs(value)

    return gross_exposure

def net_exposure(portfolio):
    net_exposure = 0

    for value in portfolio.values():
        net_exposure += value

    return net_exposure

def asset_returns(prices):
    prices = prices.pct_change().dropna()
    return prices
        
def portfolio_pnl(returns, portfolio):
    pnl = 0
    for ticker, exposure in portfolio.items():
        pnl = pnl + returns[ticker] * exposure
    return pnl

def cumulative_portfolio_pnl(returns,portfolio):
    return portfolio_pnl(returns,portfolio).cumsum()

if __name__ == "__main__": 
    pass 





