from django import template

register = template.Library()

@register.filter
def initials(user):
    """
    بر اساس first_name/last_name یا username دو حرف اول را نمایش می‌دهد.
    """
    name = (user.get_full_name() or user.username or "").strip()
    if not name:
        return "U"
    parts = name.split()
    if len(parts) >= 2:
        return (parts[0][:1] + parts[1][:1]).upper()
    return name[:2].upper()
