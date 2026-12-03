def construire():
    return "".join(f"ligne {i}\n" for i in range(60000))
print(len(construire()))
