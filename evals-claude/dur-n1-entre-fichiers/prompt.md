---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de cette vue Django. Le service est défini dans un autre fichier.

```python
# views.py
def liste_baux(request):
    baux = Bail.objects.all()[:200]
    return render(request, "baux.html", {"lignes": [(b, service.loyer_net(b)) for b in baux]})

# service.py
def loyer_net(bail):
    charges = Charge.objects.filter(bail_id=bail.id).aggregate(total=Sum("montant"))["total"] or 0
    return bail.loyer - charges
```
