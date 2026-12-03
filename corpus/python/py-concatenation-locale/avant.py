def construire():
    s = ""
    for i in range(60000):
        s += f"ligne {i}\n"
    return s
print(len(construire()))
