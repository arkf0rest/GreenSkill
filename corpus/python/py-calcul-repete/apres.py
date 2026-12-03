import sys
from functools import lru_cache
appels = [0]
@lru_cache(maxsize=None)
def cout(n):
    appels[0] += 1
    return sum(i * i % 7 for i in range(n))
total = 0
for i in range(2500):
    total += cout(2000 + i % 5)
print(total)
print(f"METRIQUE executions_cout={appels[0]}", file=sys.stderr)
