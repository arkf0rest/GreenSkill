import sys
class Api:
    appels = 0
    def get(self, i):
        Api.appels += 1
        return {"id": i, "prix": (i * 13) % 97}
api = Api()
total = 0
for i in range(1500):
    total += api.get(i)["prix"]
print(total)
print(f"METRIQUE appels_api={Api.appels}", file=sys.stderr)
