"""Compact last-check age, independent of UI and network."""

def format_age(updated_at, now):
    if updated_at is None:
        return ''
    minutes = max(0, int((now - updated_at) // 60))
    if minutes > 30:
        return '(+30m)'
    return f'(~{minutes}m)'
