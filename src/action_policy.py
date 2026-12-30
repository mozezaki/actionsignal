"""Deterministic policy over extracted facts, not a text classifier.

Experimental proposal; extraction quality must be evaluated separately.
No label is inferred from topic, urgency words alone, or model confidence.
"""
from datetime import datetime,timezone
def aware(value):
    if not value:return None
    try:
        d=datetime.fromisoformat(value.replace('Z','+00:00'))
        return d.astimezone(timezone.utc) if d.tzinfo else None
    except (ValueError,AttributeError):return None
def decide(facts):
    action=facts.get('action_status','unknown')
    if action in ['none','optional','resolved']:return 'non_urgent'
    if facts.get('contradictory') is True:return 'unclear'
    if action!='required':return 'unclear'
    if facts.get('explicit_immediate') is True:return 'urgent'
    received=aware(facts.get('received_at'));deadline=aware(facts.get('deadline_at'))
    if received is None or deadline is None:return 'unclear'
    hours=(deadline-received).total_seconds()/3600
    # A past deadline alone does not establish that action is still possible/required.
    if hours<0:return 'unclear'
    return 'urgent' if hours<=48 else 'non_urgent'
