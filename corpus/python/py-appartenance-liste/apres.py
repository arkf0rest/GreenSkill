a = list(range(0, 8000, 2))
b = list(range(0, 8000, 3))
bs = set(b)
res = [x for x in a if x in bs]
print(len(res), sum(res))
