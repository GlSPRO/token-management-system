from rest_framework import permissions


class IsIssuer(permissions.BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'userprofile', None)
        return profile is not None and profile.role == profile.ROLE_ISSUER and profile.issuer is not None


class IsLabel(permissions.BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'userprofile', None)
        return profile is not None and profile.role == profile.ROLE_LABEL and profile.label is not None


class IsInvestor(permissions.BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, 'userprofile', None)
        return profile is not None and profile.role == profile.ROLE_INVESTOR and profile.investor is not None
