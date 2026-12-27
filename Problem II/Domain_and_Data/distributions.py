class DiscreteDistribution:
    def __init__(self, values, probs):
        self.values = values
        self.probs = probs
        self._cdf = self.CDF_table()

    def draw(self, u):
        for value, cum_prob in zip(self.values, self._cdf):
            if u < cum_prob:  # lower bound inclusive, upper bound exclusive
                return value
        return self.values[-1]

    def theoretical_mean(self):
        return sum(v * p for v, p in zip(self.values, self.probs))

    def CDF_table(self):
        cdf = []
        total = 0.0
        for prob in self.probs:
            total += prob
            cdf.append(total)
        cdf[-1] = 1.0  
        return cdf
    
