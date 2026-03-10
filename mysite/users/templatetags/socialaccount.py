"""
Custom template tags to handle social login gracefully when no OAuth apps are configured.
"""
from django import template
from allauth.socialaccount.adapter import get_adapter

register = template.Library()


@register.simple_tag
def provider_login_url(provider, **kwargs):
    """
    Custom template tag that wraps allauth's provider_login_url.
    Returns empty string if no OAuth app is configured for the provider.
    """
    try:
        adapter = get_adapter()
        provider_obj = adapter.get_provider(None, provider)
        if provider_obj is None:
            return ''
        return provider_obj.get_login_url(**kwargs)
    except Exception:
        return ''


@register.simple_tag
def social_login_providers():
    """
    Returns a list of available social login providers.
    Returns empty list if no OAuth apps are configured.
    """
    try:
        adapter = get_adapter()
        return adapter.list_providers(None)
    except Exception:
        return []

