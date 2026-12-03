a = list(range(0, 8000, 2))
b = list(range(0, 8000, 3))
res = [x for x in a if x in b]
print(len(res), sum(res))
