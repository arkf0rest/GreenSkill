from .models import Queue, Ticket


def ids_publics():
    return [q.pk for q in Queue.objects.filter(allow_public_submission=True)]


def tickets_a_escalader(queue):
    for ticket in (
        queue.ticket_set.filter(status__in=[1, 2])
        .exclude(priority=1)
        .filter(on_hold=False)
    ):
        ticket.notify()
