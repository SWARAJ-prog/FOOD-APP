"""
Custom Social Account Adapter to handle missing SocialApp configurations gracefully.
This prevents the DoesNotExist error when social login buttons are rendered without
configured OAuth credentials in the database.
"""

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Custom adapter that gracefully handles cases when no SocialApp
    has been configured in the database.
    """

    def get_app(self, request, provider, client_id=None):
        """
        Override the default get_app method to return None gracefully
        when no SocialApp is found, instead of raising DoesNotExist.
        
        This allows the login page to render even without OAuth credentials
        configured, though social login buttons won't function without them.
        """
        try:
            return super().get_app(request, provider, client_id)
        except Exception:
            # Return None gracefully instead of raising DoesNotExist
            # This allows the login page to render without social login working
            return None
    
    def get_provider(self, request, provider, client_id=None):
        """
        Override get_provider to handle the case when no SocialApp is configured.
        Returns None instead of raising ValueError when app is missing.
        """
        app = self.get_app(request, provider=provider, client_id=client_id)
        if app is None:
            # Return None instead of trying to create provider with missing app
            return None
        
        # Import here to avoid circular imports
        from allauth.socialaccount.providers import registry
        provider_class = registry.get_class(provider)
        return provider_class(request, app=app)

