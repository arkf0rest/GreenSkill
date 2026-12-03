import sys
class Api:
    appels = 0
    def get_many(self, ids):
        Api.appels += 1
        return [{"id": i, "prix": (i * 13) % 97} for i in ids]
api = Api()
total = sum(x["prix"] for x in api.get_many(range(1500)))
print(total)
print(f"METRIQUE appels_api={Api.appels}", file=sys.stderr)
