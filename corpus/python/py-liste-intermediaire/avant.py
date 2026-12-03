import sys, tracemalloc
tracemalloc.start()
total = sum([x * x for x in range(400000)])
pic = tracemalloc.get_traced_memory()[1]
print(total)
print(f"METRIQUE pic_memoire_ko={pic // 1024}", file=sys.stderr)
