---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de cet endpoint :

```python
def api_biens(request):
    page = int(request.GET.get("page", 1))
    qs = Bien.objects.order_by("id").values("id", "adresse", "loyer")
    return JsonResponse(list(qs[(page - 1) * 50: page * 50]), safe=False)
```
