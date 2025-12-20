def signal_to_weights(signal):
    """
    Equal weight across active signals
    """
    weights = signal.div(signal.sum(axis=1), axis = 0)
    return weights.fillna(0)