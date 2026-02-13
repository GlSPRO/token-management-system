from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.permissions import AllowAny
from rest_framework import renderers
from rest_framework.schemas import get_schema_view
from . import views
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

router = DefaultRouter()
router.register(r'tokens', views.TokenViewSet)
router.register(r'issuers', views.IssuerViewSet)
router.register(r'labels', views.LabelViewSet)
router.register(r'investors', views.InvestorViewSet)
router.register(r'holdings', views.HoldingViewSet)
router.register(r'transactions', views.TransactionViewSet)
router.register(r'price-history', views.PriceHistoryViewSet)
router.register(r'emissions', views.EmissionViewSet)
router.register(r'deals-emitter-label', views.DealEmitterLabelViewSet)
router.register(r'deals-label-investor', views.DealLabelInvestorViewSet)
router.register(r'label-balances', views.LabelBalanceViewSet)
router.register(r'investor-balances', views.InvestorBalanceViewSet)
router.register(r'payouts', views.PayoutViewSet)
router.register(r'user-profiles', views.UserProfileViewSet)
router.register(r'user-preferences', views.UserPreferenceViewSet, basename='user-preferences')
router.register(r'orders', views.TokenOrderViewSet)
router.register(r'dividend-schedules', views.DividendScheduleViewSet)
router.register(r'dividend-payouts', views.DividendPayoutViewSet)
router.register(r'analytics-snapshots', views.AnalyticsSnapshotViewSet)
router.register(r'announcements', views.AnnouncementViewSet, basename='announcements')
router.register(r'token-requests', views.TokenCreationRequestViewSet, basename='token-requests')

schema_view = get_schema_view(
    title='Tockens API',
    description='Auto-generated API schema',
    version='1.0.0',
    permission_classes=[AllowAny],
    renderer_classes=[renderers.JSONOpenAPIRenderer],
)

urlpatterns = [
    path('', include(router.urls)),
    path('session/login/', views.SessionLoginView.as_view(), name='session_login'),
    path('session/logout/', views.SessionLogoutView.as_view(), name='session_logout'),
    path('investor/withdraw/', views.InvestorWithdrawView.as_view(), name='investor_withdraw'),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/reset_password/', views.PasswordResetView.as_view(), name='password_reset'),
    path('auth/me/', views.MeView.as_view(), name='me'),
    path('dashboard/issuer/', views.IssuerDashboard.as_view(), name='dashboard_issuer'),
    path('dashboard/label/', views.LabelDashboard.as_view(), name='dashboard_label'),
    path('dashboard/investor/', views.InvestorDashboard.as_view(), name='dashboard_investor'),
    path('auth/token/', views.UsernameOrEmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('emitter/base_index/', views.BaseIndexView.as_view(), name='emitter_base_index'),
    path('emitter/label_indexes/', views.LabelIndexView.as_view(), name='emitter_label_indexes'),
    path('emitter/tokens/', views.EmitterTokenListView.as_view(), name='emitter_tokens'),
    path('emitter/tokens/create/', views.EmitterTokenCreateView.as_view(), name='emitter_token_create'),
    path('emitter/deals/', views.EmitterDealView.as_view(), name='emitter_deal'),
    path('label/stats/', views.LabelStatsView.as_view(), name='label_stats'),
    path('label/tokens/', views.LabelTokensView.as_view(), name='label_tokens'),
    path('label/buy/', views.LabelBuyView.as_view(), name='label_buy'),
    path('label/requests/send/', views.LabelRequestCreateView.as_view(), name='label_request_create'),
    path('label/requests/', views.LabelRequestListView.as_view(), name='label_requests'),
    path('label/requests/<int:pk>/<str:action>/', views.LabelRequestActionView.as_view(), name='label_request_action'),
    path('label/demand/recommendation/', views.LabelDemandRecommendationView.as_view(), name='label_demand_recommendation'),
    path('label/wallet/deposit/', views.LabelWalletDepositView.as_view(), name='label_wallet_deposit'),
    path('label/investor_requests/', views.LabelInvestorRequestListView.as_view(), name='label_investor_requests'),
    path('label/investor_requests/<int:pk>/<str:action>/', views.LabelInvestorRequestActionView.as_view(), name='label_investor_request_action'),
    path('label/balances/', views.LabelBalanceView.as_view(), name='label_balances'),
    path('label/deals/create/', views.LabelDealCreateView.as_view(), name='label_deal_create'),
    path('label/deals/', views.LabelDealsView.as_view(), name='label_deals'),
    path('label/deals/export/', views.LabelDealsExportView.as_view(), name='label_deals_export'),
    path('label/deals/import/', views.LabelDealsImportView.as_view(), name='label_deals_import'),
    path('label/index/', views.LabelIndexDataView.as_view(), name='label_index'),
    path('label/history/', views.LabelHistoryView.as_view(), name='label_history'),
    path('label/news/', views.LabelNewsView.as_view(), name='label_news'),
    path('label/profile/update/', views.LabelProfileUpdateView.as_view(), name='label_profile_update'),
    path('label/profit/', views.LabelProfitView.as_view(), name='label_profit'),
    path('emitter/label_requests/', views.EmitterLabelRequestListView.as_view(), name='emitter_label_requests'),
    path('emitter/label_requests/pending_count/', views.EmitterLabelRequestCounterView.as_view(), name='emitter_label_requests_count'),
    path('emitter/label_requests/<int:pk>/<str:action>/', views.EmitterLabelRequestActionView.as_view(), name='emitter_label_request_action'),
    path('investor/requests/', views.InvestorRequestCreateView.as_view(), name='investor_request_create'),
    path('investor/requests/list/', views.InvestorRequestListView.as_view(), name='investor_request_list'),
    path('investor/requests/<int:pk>/execute/', views.InvestorRequestExecuteView.as_view(), name='investor_request_execute'),
    path('investor/labels/', views.InvestorLabelsListView.as_view(), name='investor_labels_list'),
    path('investor/labels/<int:label_id>/tokens/', views.InvestorLabelTokensView.as_view(), name='investor_label_tokens'),
    path('investor/portfolio/', views.InvestorPortfolioView.as_view(), name='investor_portfolio'),
    path('investor/payouts/', views.InvestorPayoutsView.as_view(), name='investor_payouts'),
    path('investor/roi/', views.InvestorROIView.as_view(), name='investor_roi'),
    path('schema/', schema_view, name='openapi_schema'),
    path('openapi.yaml', views.OpenAPISpecView.as_view(), name='openapi_spec'),
    path('docs/', views.SwaggerDocsView.as_view(), name='swagger_docs'),
]
