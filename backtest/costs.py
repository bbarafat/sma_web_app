def apply_transaction_costs(weights, returns,cost_per_turnover):
    """
    Apply proportional transaction costs based on turnover
    """
    turnover = weights.diff().abs().sum(axis=1).fillna(0)
    costs = cost_per_turnover * turnover
    return returns - costs, turnover