from django.contrib import admin
from django.urls import path, include
from tokens.views import (
    LandingPageView,
    TopLabelsView,
    InvestorPortalView,
    IssuerPortalView,
    LabelPortalView,
)

urlpatterns = [
    path('', LandingPageView.as_view(), name='landing'),
    path('labels/top/', TopLabelsView.as_view(), name='top-labels'),
    path('investor/portal/', InvestorPortalView.as_view(), name='investor-portal'),
    path('issuer/portal/', IssuerPortalView.as_view(), name='issuer-portal'),
    path('label/portal/', LabelPortalView.as_view(), name='label-portal'),
    path('admin/', admin.site.urls),
    path('api/', include('tokens.urls')),
]
