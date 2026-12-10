from decimal import Decimal, InvalidOperation
from datetime import date


def number(value, *, nonnegative=False):
    if isinstance(value, bool) or value is None:
        raise ValueError('invalid number')
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('invalid number') from None
    if not n.is_finite() or (nonnegative and n < 0):
        raise ValueError('invalid number')
    return n


def monthly_reference(history):
    """Twelve complete months, oldest first; None means unavailable.

    Illustrative policy: low months are flagged, not proven stockouts.
    Compare six- and twelve-month references when both are supported.
    """
    if not isinstance(history, list) or len(history) != 12:
        raise ValueError('expected 12 months')
    data = [None if v is None else number(v, nonnegative=True) for v in history]
    def window(values, minimum):
        observed = [v for v in values if v is not None]
        if len(observed) < minimum:
            return None
        mean = sum(observed) / len(observed)
        if mean <= 0:
            return None
        retained = [v for v in observed if v >= mean * Decimal('0.75')]
        if len(retained) < minimum:
            return None
        return sum(retained) / len(retained)
    m6, m12 = window(data[-6:], 2), window(data, 5)
    if m6 is None:
        return m12
    if m12 is None:
        return m6
    return max(m6, m12) if abs(m6-m12)/m12 <= Decimal('0.25') else m6


def coverage_days(balance, reference):
    balance = number(balance)
    if balance <= 0:
        return Decimal(0)
    if reference is None:
        return None
    reference = number(reference, nonnegative=True)
    return balance / reference * 30 if reference > 0 else None


def band(days):
    if days is None:
        return 'Sem referência'
    if days <= 0:
        return '0 dias'
    for limit in (7, 14, 21, 28):
        if days <= limit:
            return f'Até {limit} dias'
    return 'Acima de 28 dias'


def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('empty snapshot')
    seen = set()
    for r in rows:
        if not isinstance(r, dict):
            raise ValueError('invalid row')
        key = r.get('key')
        if not isinstance(key, str) or not key or key.strip() != key or key in seen:
            raise ValueError('invalid or duplicate key')
        seen.add(key)
        if r.get('origin') not in ('60', '70'):
            raise ValueError('invalid origin')
        for field in ('active','suspended','sale_enabled'):
            if type(r.get(field)) is not bool:
                raise ValueError('invalid flag')
        number(r['balance'])
        for field in ('process_qty','finished_po_qty','material_po_qty'):
            number(r[field], nonnegative=True)
        monthly_reference(r['history'])
    return rows


def replenishment(r):
    if number(r['process_qty']) > 0:
        return 'Em processo', 0
    if r['origin'] == '70' and number(r['finished_po_qty']) > 0:
        return 'OC de PA', 1
    if r['origin'] == '60' and number(r['material_po_qty']) > 0:
        return 'OC de MP', 2
    return 'Sem reposição identificada', 3


def analyze(rows):
    suspension, activation, review = [], [], []
    for r in validate(rows):
        if not r['active']:
            continue
        ref = monthly_reference(r['history'])
        days = coverage_days(r['balance'], ref)
        situation, priority = replenishment(r)
        item = dict(key=r['key'], origin=r['origin'], balance=number(r['balance']),
                    reference=ref, coverage=days, classification=band(days),
                    supply=situation, supply_priority=priority)
        if not r['suspended'] and r['sale_enabled']:
            if days is None:
                review.append(dict(item, reason='saldo positivo sem referência de demanda'))
            elif days <= 28:
                suspension.append(item)
        elif r['suspended'] and item['balance'] > 0:
            if days is None:
                review.append(dict(item, reason='possível ativação sem referência de demanda'))
            else:
                activation.append(item)
    # Explicit illustrative lexicographic policy, not proprietary scoring.
    suspension.sort(key=lambda x:(x['supply_priority'], x['coverage'], -(x['reference'] or 0), x['key']))
    activation.sort(key=lambda x:(-x['coverage'], -(x['reference'] or 0), x['key']))
    for group in (suspension, activation):
        for rank, item in enumerate(group, 1):
            item['rank'] = rank
            item.pop('supply_priority')
    for item in review:
        item.pop('supply_priority')
    return dict(suspension=suspension, activation=activation, review=sorted(review,key=lambda x:x['key']))


def transitions(previous, current, observed_on):
    """Compare only shared keys; absence is not a release."""
    if date.fromisoformat(observed_on).isoformat() != observed_on:
        raise ValueError('invalid date')
    old = {r['key']:r for r in validate(previous)}
    new = {r['key']:r for r in validate(current)}
    events = []
    for key in sorted(old.keys() & new.keys()):
        if old[key]['suspended'] != new[key]['suspended']:
            events.append(dict(key=key, observed_on=observed_on,
                               event='suspended' if new[key]['suspended'] else 'released'))
    return dict(events=events, added=sorted(new.keys()-old.keys()), missing=sorted(old.keys()-new.keys()))
