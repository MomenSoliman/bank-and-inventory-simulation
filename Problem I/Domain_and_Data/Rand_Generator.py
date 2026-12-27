class RandomGenerator:
    """Uniform [0, 1) generator: an LCG engine with a mid-square output step."""

    def __init__(self, seed):
        self._state = seed
        self._a = 1664525
        self._c = 1013904223
        self._m = 2 ** 32


    def _next_state(self):
        """Advance the LCG one step and return the new state."""
        self._state = (self._a * self._state + self._c) % self._m
        return self._state

    def _mid_square(self, value):
        """Square value, pad to 20 digits, and return the middle 4 digits as an int."""
        squared = str(value ** 2).zfill(20)
        return int(squared[8:12])

    def random(self):
        """Return a float in [0, 1)."""
        return self._mid_square(self._next_state()) / 10000    
