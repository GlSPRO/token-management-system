import csv
import io
import json
import logging
from pathlib import Path
from decimal import Decimal
from datetime import datetime

from django.utils import timezone
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.db import models, transaction
from django.http import HttpResponse, FileResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import (
    Issuer,
    Token,
    Label,
    Investor,
    Holding,
    Transaction,
    PriceHistory,
    UserProfile,
    UserPreference,
    TokenOrder,
    DividendSchedule,
    DividendPayout,
    AnalyticsSnapshot,
    Announcement,
    TokenCreationRequest,
    Emission,
    DealEmitterLabel,
    DealLabelInvestor,
    LabelBalance,
    InvestorBalance,
    Payout,
)
from .serializers import (
    IssuerSerializer, TokenSerializer, LabelSerializer, InvestorSerializer,
    HoldingSerializer, TransactionSerializer, PriceHistorySerializer,
    IssuerSellSerializer, LabelSellSerializer, UserPreferenceSerializer,
    TokenOrderSerializer, DividendScheduleSerializer, DividendPayoutSerializer,
    AnalyticsSnapshotSerializer, AnnouncementSerializer, TokenCreationRequestSerializer,
    LabelTokenSerializer, LabelPurchaseSerializer, LabelOrderSerializer,
    LabelDealSerializer, LabelHistorySerializer, LabelProfileSerializer,
    InvestorPurchaseSerializer, TokenCreateSerializer, EmitterDealSerializer,
    LabelSaleSerializer, LabelBalanceSerializer, InvestorBalanceSerializer,
    EmissionSerializer, DealEmitterLabelSerializer, DealLabelInvestorSerializer, PayoutSerializer,
    LabelInvestorOrderSerializer, InvestorOrderSerializer, EmitterLabelOrderSerializer,
    UsernameOrEmailTokenObtainPairSerializer,
)
from .permissions import IsIssuer, IsLabel, IsInvestor
from .utils import send_telegram_message
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import UserSerializer, UserProfileSerializer, RegistrationSerializer, PasswordResetSerializer

from django.contrib.auth.models import User

logger = logging.getLogger(__name__)


class UsernameOrEmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = UsernameOrEmailTokenObtainPairSerializer

def _parse_report_date(raw_value):
    if not raw_value:
        return None
    try:
        return datetime.strptime(raw_value, '%Y-%m-%d').date()
    except ValueError:
        return None



class TokenViewSet(viewsets.ModelViewSet):
    queryset = Token.objects.all()
    serializer_class = TokenSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
    def update_price(self, request, pk=None):
        token = self.get_object()
        price = request.data.get('price')
        try:
            token.price = price
            token.save()
            PriceHistory.objects.create(token=token, price=price)
        except Exception as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'price updated'})


class IssuerViewSet(viewsets.ModelViewSet):
    queryset = Issuer.objects.all()
    serializer_class = IssuerSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
    def sell_to_label(self, request, pk=None):
        serializer = IssuerSellSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        issuer = self.get_object()
        token = get_object_or_404(Token, pk=serializer.validated_data['token_id'])
        label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
        if not label.primary_token:
            return Response({'detail': 'Лейбл не имеет назначенного токена'}, status=status.HTTP_400_BAD_REQUEST)
        if label.primary_token_id != token.id:
            return Response({'detail': 'Лейбл может работать только со своим токеном'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            issuer.sell_to_label(token, label, serializer.validated_data['quantity'], serializer.validated_data['price_per_unit'])
        except Exception as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'sold'})


class LabelViewSet(viewsets.ModelViewSet):
    queryset = Label.objects.all()
    serializer_class = LabelSerializer

    @action(detail=True, methods=['post'], permission_classes=[IsLabel])
    def sell_to_investor(self, request, pk=None):
        serializer = LabelSellSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        label = self.get_object()
        token = label.primary_token
        if token is None:
            return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
        investor = get_object_or_404(Investor, pk=serializer.validated_data['investor_id'])
        try:
            label.sell_to_investor(token, investor, serializer.validated_data['quantity'], serializer.validated_data['price_per_unit'])
        except Exception as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'sold'})


class InvestorViewSet(viewsets.ModelViewSet):
    queryset = Investor.objects.all()
    serializer_class = InvestorSerializer

    @action(detail=True, methods=['get'], permission_classes=[IsInvestor])
    def portfolio(self, request, pk=None):
        investor = self.get_object()
        holdings = Holding.objects.filter(investor=investor)
        data = {
            'investor': InvestorSerializer(investor).data,
            'holdings': HoldingSerializer(holdings, many=True).data,
            'portfolio_value': str(investor.portfolio_value()),
        }
        return Response(data)


class HoldingViewSet(viewsets.ModelViewSet):
    queryset = Holding.objects.all()
    serializer_class = HoldingSerializer


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all().order_by('-created_at')
    serializer_class = TransactionSerializer


class PriceHistoryViewSet(viewsets.ModelViewSet):
    queryset = PriceHistory.objects.all().order_by('-created_at')
    serializer_class = PriceHistorySerializer


class EmissionViewSet(viewsets.ModelViewSet):
    queryset = Emission.objects.all().order_by('-created_at')
    serializer_class = EmissionSerializer


class DealEmitterLabelViewSet(viewsets.ModelViewSet):
    queryset = DealEmitterLabel.objects.all().order_by('-created_at')
    serializer_class = DealEmitterLabelSerializer


class DealLabelInvestorViewSet(viewsets.ModelViewSet):
    queryset = DealLabelInvestor.objects.all().order_by('-created_at')
    serializer_class = DealLabelInvestorSerializer


class LabelBalanceViewSet(viewsets.ModelViewSet):
    queryset = LabelBalance.objects.all().order_by('-updated_at')
    serializer_class = LabelBalanceSerializer


class InvestorBalanceViewSet(viewsets.ModelViewSet):
    queryset = InvestorBalance.objects.all().order_by('-updated_at')
    serializer_class = InvestorBalanceSerializer


class PayoutViewSet(viewsets.ModelViewSet):
    queryset = Payout.objects.all().order_by('-created_at')
    serializer_class = PayoutSerializer


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer


class UserPreferenceViewSet(viewsets.ModelViewSet):
    serializer_class = UserPreferenceSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return UserPreference.objects.filter(user=user).order_by('-created_at')
        return UserPreference.objects.none()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class TokenOrderViewSet(viewsets.ModelViewSet):
    queryset = TokenOrder.objects.all().order_by('-created_at')
    serializer_class = TokenOrderSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DividendScheduleViewSet(viewsets.ModelViewSet):
    queryset = DividendSchedule.objects.all().order_by('-scheduled_for')
    serializer_class = DividendScheduleSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
    def execute(self, request, pk=None):
        schedule = self.get_object()
        try:
            schedule.execute_schedule()
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'schedule executed'})


class DividendPayoutViewSet(viewsets.ModelViewSet):
    queryset = DividendPayout.objects.all().order_by('-created_at')
    serializer_class = DividendPayoutSerializer


class AnalyticsSnapshotViewSet(viewsets.ModelViewSet):
    queryset = AnalyticsSnapshot.objects.all().order_by('-as_of')
    serializer_class = AnalyticsSnapshotSerializer


class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = Announcement.objects.all().order_by('-created_at')
        if user.is_authenticated:
            profile = getattr(user, 'userprofile', None)
            if profile and profile.role == UserProfile.ROLE_ISSUER and profile.issuer:
                return queryset.filter(issuer=profile.issuer)
        return queryset.none()

    def perform_create(self, serializer):
        profile = getattr(self.request.user, 'userprofile', None)
        serializer.save(issuer=profile.issuer)


class TokenCreationRequestViewSet(viewsets.ModelViewSet):
    serializer_class = TokenCreationRequestSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = TokenCreationRequest.objects.all().order_by('-created_at')
        if not user.is_authenticated:
            return queryset.none()
        profile = getattr(user, 'userprofile', None)
        if profile and profile.role == UserProfile.ROLE_ISSUER and profile.issuer:
            return queryset.filter(issuer=profile.issuer)
        if profile and profile.role == UserProfile.ROLE_LABEL and profile.label:
            return queryset.filter(label=profile.label)
        return queryset.none()

    def perform_create(self, serializer):
        profile = getattr(self.request.user, 'userprofile', None)
        issuer = profile.issuer if profile and profile.issuer else None
        if not issuer:
            raise PermissionDenied('Доступ только для эмитента')
        serializer.save(issuer=issuer, label=profile.label if profile else None)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        token_request = self.get_object()
        if token_request.status not in [TokenCreationRequest.STATUS_NEW, TokenCreationRequest.STATUS_REJECTED]:
            return Response({'detail': 'Запрос уже обработан'}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            token_request.status = TokenCreationRequest.STATUS_APPROVED
            token_request.save(update_fields=['status'])
            token = Token.objects.create(
                issuer=token_request.issuer,
                name=token_request.token_name,
                symbol=token_request.symbol,
                max_supply=token_request.quantity,
                total_minted=Decimal('0'),
                price=token_request.price,
                description=token_request.description,
            )
            return Response({'detail': 'Запрос одобрен', 'token_id': token.id})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        token_request = self.get_object()
        token_request.status = TokenCreationRequest.STATUS_REJECTED
        token_request.save(update_fields=['status'])
        return Response({'detail': 'Запрос отклонён'})

    @action(detail=True, methods=['post'])
    def fulfill(self, request, pk=None):
        token_request = self.get_object()
        if token_request.status != TokenCreationRequest.STATUS_APPROVED:
            return Response({'detail': 'Сначала необходимо одобрить запрос'}, status=status.HTTP_400_BAD_REQUEST)
        token_request.status = TokenCreationRequest.STATUS_FULFILLED
        token_request.save(update_fields=['status'])
        return Response({'detail': 'Отмечено как выполненный выпуск'})


class LandingPageView(TemplateView):
    template_name = 'tokens/landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['contact_email'] = settings.CONTACT_EMAIL
        return context


class SessionLoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response({'detail': 'Неверные учетные данные'}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        profile = getattr(user, 'userprofile', None)
        return Response({'detail': 'ok', 'role': getattr(profile, 'role', None)})


@method_decorator(csrf_exempt, name='dispatch')
class SessionLogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        logout(request)
        response = Response({'detail': 'logged_out'})
        response.delete_cookie('session_active')
        response.delete_cookie('tockens_access')
        return response


@method_decorator(csrf_exempt, name='dispatch')
class InvestorWithdrawView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [SessionAuthentication, BasicAuthentication]

    def post(self, request):
        profile = getattr(request.user, 'userprofile', None)
        if not profile or profile.role != UserProfile.ROLE_INVESTOR or not profile.investor:
            return Response({'detail': 'Доступ только для инвесторов'}, status=status.HTTP_403_FORBIDDEN)
        amount = request.data.get('amount')
        try:
            amount = Decimal(str(amount))
        except Exception:
            return Response({'detail': 'Некорректная сумма'}, status=status.HTTP_400_BAD_REQUEST)
        if amount <= 0:
            return Response({'detail': 'Введите положительную сумму'}, status=status.HTTP_400_BAD_REQUEST)
        investor = profile.investor
        if investor.cash_balance < amount:
            return Response({'detail': 'Недостаточно средств'}, status=status.HTTP_400_BAD_REQUEST)
        investor.cash_balance -= amount
        investor.save(update_fields=['cash_balance'])
        return Response({'detail': 'Заявка на вывод принята', 'remaining': str(investor.cash_balance)})


class InvestorPortalView(LoginRequiredMixin, TemplateView):
    template_name = 'investor/dashboard.html'
    login_url = '/admin/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        profile = getattr(request.user, 'userprofile', None)
        if not profile or profile.role != UserProfile.ROLE_INVESTOR or not profile.investor:
            raise PermissionDenied('Инвесторский профиль не найден')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        investor = self.request.user.userprofile.investor
        labels = Label.objects.all().order_by('name')
        label_payload = []
        for label in labels:
            label_payload.append({
                'id': label.id,
                'name': label.name,
                'cash_balance': float(label.cash_balance or Decimal('0')),
                'popularity': float(label.popularity_score or Decimal('0')),
                'profitability': float(label.profitability_score or Decimal('0')),
                'sales_limit': float(label.sales_limit or Decimal('0')),
                'avatar_url': label.avatar_url or '',
            })
        context.update({
            'investor': investor,
            'labels': labels,
            'labels_payload': label_payload,
            'contact_email': settings.CONTACT_EMAIL,
        })
        return context


class InvestorLabelsListView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        payload = []
        for label in Label.objects.all().order_by('name'):
            payload.append({
                'id': label.id,
                'name': label.name,
                'cash_balance': float(label.cash_balance or Decimal('0')),
                'popularity': float(label.popularity_score or Decimal('0')),
                'profitability': float(label.profitability_score or Decimal('0')),
                'sales_limit': float(label.sales_limit or Decimal('0')),
                'avatar_url': label.avatar_url or '',
            })
        return Response({'labels': payload})


class IssuerPortalView(LoginRequiredMixin, TemplateView):
    template_name = 'emitter/dashboard.html'
    login_url = '/admin/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        profile = getattr(request.user, 'userprofile', None)
        if not profile or profile.role != UserProfile.ROLE_ISSUER or not profile.issuer:
            raise PermissionDenied('Доступ только для эмитентов')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        issuer = self.request.user.userprofile.issuer
        tokens = Token.objects.filter(issuer=issuer)
        transactions_qs = Transaction.objects.filter(token__issuer=issuer).order_by('-created_at')
        transactions = list(transactions_qs[:20])
        orders = TokenOrder.objects.filter(token__issuer=issuer, label__isnull=False).select_related('token', 'label').order_by('-created_at')[:10]

        total_minted = sum((t.total_minted or Decimal('0')) for t in tokens)
        available_supply = sum(
            max((t.max_supply or Decimal('0')) - (t.total_minted or Decimal('0')), Decimal('0'))
            for t in tokens if t.max_supply
        )
        revenue = sum((tx.quantity * tx.price_per_unit) for tx in transactions if tx.tx_type == Transaction.TYPE_ISSUE)
        active_labels = len({order.label.name for order in orders if order.label})
        last_issue = transactions_qs.filter(tx_type=Transaction.TYPE_ISSUE).first()

        tokens_payload = []
        for token in tokens:
            available = None
            if token.max_supply is not None:
                available = max(token.max_supply - (token.total_minted or Decimal('0')), Decimal('0'))
            tokens_payload.append({
                'id': token.id,
                'name': token.name,
                'symbol': token.symbol,
                'supply': token.total_minted,
                'max_supply': token.max_supply,
                'available': available,
                'price': token.price,
                'created': token.created_at,
                'is_active': token.is_active,
                'status': 'Активен' if token.is_active else 'Приостановлен',
                'description': token.description,
            })
        if not tokens_payload:
            tokens_payload = [
                {'id': 0, 'name': 'AUR Token', 'symbol': 'AUR', 'supply': 500000, 'max_supply': 1000000, 'available': 500000,
                 'price': Decimal('12.5'), 'is_active': True, 'status': 'Активен', 'description': 'Музыкальная сеть Aurora'},
            ]

        orders_payload = [
            {
                'id': order.id,
                'token': order.token.symbol if order.token else '',
                'label': order.label.name if order.label else '',
                'quantity': order.quantity,
                'price': order.price_per_unit,
                'status': order.status,
                'created_at': order.created_at,
            } for order in orders
        ]

        history = list(transactions_qs.filter(tx_type=Transaction.TYPE_ISSUE))
        analytics_points = []
        emissions_table = []
        if history:
            for tx in history[::-1]:
                analytics_points.append({'label': tx.created_at.strftime('%d.%m'), 'value': float(tx.quantity * tx.price_per_unit)})
                emissions_table.append({
                    'date': tx.created_at,
                    'token': tx.token.symbol,
                    'quantity': tx.quantity,
                    'comment': f"Продажа лейблу {tx.to_name}" if tx.to_name else 'Выпуск токена',
                })
            analytics_points = analytics_points[:12]
        else:
            start = timezone.now() - timezone.timedelta(days=60)
            for i in range(12):
                analytics_points.append({
                    'label': (start + timezone.timedelta(days=i * 5)).strftime('%d.%m'),
                    'value': round(20000 + i * 1500, 2),
                })
            emissions_table = [
                {
                    'date': timezone.now(),
                    'token': 'AUR',
                    'quantity': 20000,
                    'comment': 'Продажа лейблу Nebula Music',
                }
            ]

        labels_summary = []
        for label in Label.objects.all():
            tokens_bought = Holding.objects.filter(label=label).aggregate(total=models.Sum('quantity'))['total'] or Decimal('0')
            labels_summary.append({
                'id': label.id,
                'name': label.name,
                'contact': getattr(label, 'contact_email', 'not-set'),
                'quantity': tokens_bought,
                'volume': label.cash_balance,
                'rating': label.popularity_score or Decimal('0'),
                'limit': label.sales_limit,
            })
        if not labels_summary:
            labels_summary = [
                {'name': 'Nebula Music', 'contact': 'nebula@example.com', 'quantity': 45000, 'volume': 520000, 'rating': Decimal('9.2')},
                {'name': 'Aurora Label', 'contact': 'aurora@example.com', 'quantity': 22000, 'volume': 230000, 'rating': Decimal('8.5')},
            ]

        announcements = Announcement.objects.filter(issuer=issuer).order_by('-created_at')[:5]
        news_payload = [
            {'title': a.title, 'text': a.message, 'timestamp': a.created_at}
            for a in announcements
        ] or [
            {'title': 'Новая эмиссия AUR', 'text': 'Запущена расширенная партия токена AUR.', 'timestamp': timezone.now()},
        ]

        token_requests = TokenCreationRequest.objects.filter(issuer=issuer).order_by('-created_at')

        context.update({
            'issuer': issuer,
            'summary': {
                'total_minted': total_minted,
                'available_supply': available_supply,
                'price': tokens.first().price if tokens else Decimal('0'),
                'revenue': revenue,
                'active_labels': active_labels,
                'last_issue': last_issue.created_at if last_issue else None,
                'last_update': timezone.now(),
            },
            'tokens': tokens_payload,
            'orders': orders_payload,
            'analytics_labels': json.dumps([p['label'] for p in analytics_points]),
            'analytics_values': json.dumps([p['value'] for p in analytics_points]),
            'news_feed': news_payload,
            'labels_summary': labels_summary,
            'labels': Label.objects.all().order_by('name'),
            'investors': Investor.objects.all().order_by('name'),
            'issuer_id': issuer.id,
            'issuer_id_js': json.dumps(issuer.id if issuer else None),
            'emissions': emissions_table,
            'token_requests': token_requests,
            'contact_email': settings.CONTACT_EMAIL,
        })
        return context


class LabelPortalView(LoginRequiredMixin, TemplateView):
    template_name = 'label/dashboard.html'
    login_url = '/admin/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        profile = getattr(request.user, 'userprofile', None)
        if not profile or profile.role != UserProfile.ROLE_LABEL or not profile.label:
            raise PermissionDenied('Недостаточно прав для доступа к панели лейбла')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        label = self.request.user.userprofile.label
        token = label.primary_token
        balances = LabelBalance.objects.filter(label=label)
        if token:
            balances = balances.filter(token=token)
        total_tokens = balances.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
        emitter_deals = DealEmitterLabel.objects.filter(label=label)
        if token:
            emitter_deals = emitter_deals.filter(token=token)
        total_cost = emitter_deals.aggregate(
            total=models.Sum(models.F('amount') * models.F('price_per_token'))
        )['total'] or Decimal('0')
        avg_price = total_cost / total_tokens if total_tokens else Decimal('0')

        investor_sales = DealLabelInvestor.objects.filter(label=label)
        if token:
            investor_sales = investor_sales.filter(token=token)
        total_revenue = investor_sales.aggregate(
            total=models.Sum(models.F('amount') * models.F('price_per_token'))
        )['total'] or Decimal('0')
        label_index = avg_price
        investor_deals = investor_sales
        if investor_deals.exists():
            qty = investor_deals.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
            val = investor_deals.aggregate(
                total=models.Sum(models.F('amount') * models.F('price_per_token'))
            )['total'] or Decimal('0')
            if qty > 0:
                label_index = val / qty

        token_filter = {'token': token} if token else {}
        context.update({
            'label': label,
            'label_token': token,
            'last_update': timezone.now(),
            'stats': {
                'total_tokens': total_tokens,
                'avg_price': avg_price,
                'available': total_tokens,
                'active_deals': investor_sales.count(),
                'total_spent': total_cost,
                'pnl': total_revenue - total_cost,
                'label_index': label_index,
            },
            'investors': Investor.objects.all().order_by('name'),
            'initial_label_requests': LabelOrderSerializer(
                TokenOrder.objects.filter(
                    label=label,
                    order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                    status__in=[
                        TokenOrder.STATUS_NEW,
                        TokenOrder.STATUS_WAIT_PAYMENT,
                        TokenOrder.STATUS_APPROVED,
                    ],
                    **token_filter,
                ).select_related('token', 'issuer').order_by('-created_at'),
                many=True,
            ).data,
            'initial_investor_requests': LabelInvestorOrderSerializer(
                TokenOrder.objects.filter(
                    label=label,
                    order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                    status__in=[
                        TokenOrder.STATUS_NEW,
                        TokenOrder.STATUS_WAIT_PAYMENT,
                        TokenOrder.STATUS_APPROVED,
                    ],
                    **token_filter,
                ).select_related('token', 'investor').order_by('-created_at'),
                many=True,
            ).data,
            'initial_demand': self._build_demand_snapshot(label, token),
            'pending_label_requests': TokenOrder.objects.filter(
                label=label,
                order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                status=TokenOrder.STATUS_NEW,
                **token_filter,
            ).count(),
            'awaiting_label_payments': TokenOrder.objects.filter(
                label=label,
                order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED],
                **token_filter,
            ).count(),
            'pending_investor_requests': TokenOrder.objects.filter(
                label=label,
                order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                status=TokenOrder.STATUS_NEW,
                **token_filter,
            ).count(),
            'awaiting_investor_payments': TokenOrder.objects.filter(
                label=label,
                order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT],
                **token_filter,
            ).count(),
            'contact_email': settings.CONTACT_EMAIL,
        })
        return context

    @staticmethod
    def _build_demand_snapshot(label, token):
        if not token:
            return {
                'tokens': [],
                'pending_requests': 0,
                'generated_at': timezone.now().isoformat(),
            }
        demand_qs = (
            TokenOrder.objects.filter(
                label=label,
                token=token,
                order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                status__in=[
                    TokenOrder.STATUS_NEW,
                    TokenOrder.STATUS_APPROVED,
                    TokenOrder.STATUS_WAIT_PAYMENT,
                ],
            )
            .values('token_id')
            .annotate(total_qty=models.Sum('quantity'))
        )
        token_ids = [entry['token_id'] for entry in demand_qs if entry['token_id']]
        tokens = {token.id: token for token in Token.objects.filter(id__in=token_ids)}
        balances = {
            balance.token_id: balance.amount
            for balance in LabelBalance.objects.filter(label=label, token_id__in=token_ids)
        }
        items = []
        for entry in demand_qs:
            token_id = entry['token_id']
            total_qty = entry['total_qty'] or Decimal('0')
            token = tokens.get(token_id)
            available = balances.get(token_id, Decimal('0'))
            recommended = max(total_qty - available, Decimal('0'))
            items.append({
                'token_id': token_id,
                'token_symbol': token.symbol if token else '',
                'token_name': token.name if token else '',
                'pending_quantity': float(total_qty),
                'available_quantity': float(available),
                'recommended_quantity': float(recommended),
            })
        pending_requests = TokenOrder.objects.filter(
            label=label,
            token=token,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
            status=TokenOrder.STATUS_NEW,
        ).count()
        return {
            'tokens': items,
            'pending_requests': pending_requests,
            'generated_at': timezone.now().isoformat(),
        }


class LabelStatsView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        token = label.primary_token
        balances = LabelBalance.objects.filter(label=label)
        if token:
            balances = balances.filter(token=token)
        total_tokens = balances.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
        emitter_deals = DealEmitterLabel.objects.filter(label=label)
        if token:
            emitter_deals = emitter_deals.filter(token=token)
        total_spent = emitter_deals.aggregate(
            total=models.Sum(models.F('amount') * models.F('price_per_token'))
        )['total'] or Decimal('0')
        investor_sales = DealLabelInvestor.objects.filter(label=label)
        if token:
            investor_sales = investor_sales.filter(token=token)
        total_revenue = investor_sales.aggregate(
            total=models.Sum(models.F('amount') * models.F('price_per_token'))
        )['total'] or Decimal('0')
        avg_price = total_spent / total_tokens if total_tokens else Decimal('0')
        token_filter = {'token': token} if token else {}
        pending_investor_requests = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
            status=TokenOrder.STATUS_NEW,
            **token_filter,
        ).count()
        awaiting_investor_payments = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
            status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT],
            **token_filter,
        ).count()
        pending_label_requests = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status=TokenOrder.STATUS_NEW,
            **token_filter,
        ).count()
        awaiting_label_payments = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED],
            **token_filter,
        ).count()
        data = {
            'total_tokens': float(total_tokens),
            'avg_price': float(avg_price),
            'available': float(total_tokens),
            'active_deals': awaiting_investor_payments,
            'total_spent': float(total_spent),
            'pnl': float(total_revenue - total_spent),
            'label_index': float(avg_price),
            'pending_investor_requests': pending_investor_requests,
            'awaiting_investor_payments': awaiting_investor_payments,
            'pending_label_requests': pending_label_requests,
            'awaiting_label_payments': awaiting_label_payments,
        }
        return Response(data)


class LabelTokensView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        token = label.primary_token
        data = LabelTokenSerializer(token, context={'label': label}).data if token else None
        return Response({'tokens': [data] if data else [], 'token': data})


class LabelBuyView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        serializer = LabelPurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        label = request.user.userprofile.label
        token = label.primary_token
        if token is None:
            return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
        quantity = serializer.validated_data['quantity']
        price = serializer.validated_data['price']

        issuer = token.issuer
        try:
            issuer.sell_to_label(token, label, quantity, price)
            TokenOrder.objects.create(
                token=token,
                issuer=issuer,
                label=label,
                order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                status=TokenOrder.STATUS_FILLED,
                quantity=quantity,
                price_per_unit=price,
                notes=serializer.validated_data.get('comment', ''),
                created_by=request.user,
                processed_at=timezone.now(),
            )
        except Exception as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'purchase completed'})


class LabelWalletDepositView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        label = request.user.userprofile.label
        amount = request.data.get('amount')
        try:
            amount = Decimal(str(amount))
        except Exception:
            return Response({'detail': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)
        if amount <= 0:
            return Response({'detail': 'Amount must be positive'}, status=status.HTTP_400_BAD_REQUEST)
        label.cash_balance += amount
        label.save(update_fields=['cash_balance'])
        return Response({'detail': 'deposit completed', 'balance': str(label.cash_balance)})


class LabelBalanceView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        token = label.primary_token
        balances = LabelBalance.objects.filter(label=label)
        if token:
            balances = balances.filter(token=token)
        balances = balances.select_related('token')
        serializer = LabelBalanceSerializer(balances, many=True)
        return Response({'balances': serializer.data, 'token': token.id if token else None})


class LabelDealCreateView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        serializer = LabelSaleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        label = request.user.userprofile.label
        token = label.primary_token
        if token is None:
            return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
        investor = get_object_or_404(Investor, pk=serializer.validated_data['investor_id'])
        amount = serializer.validated_data['amount']
        price = serializer.validated_data['price_per_token']
        total = amount * price
        if investor.cash_balance < total:
            return Response({'detail': 'Investor has insufficient funds'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                label=label,
                token=token,
                defaults={'amount': Decimal('0')}
            )
            if balance.amount < amount:
                return Response({'detail': 'Недостаточно токенов на балансе'}, status=status.HTTP_400_BAD_REQUEST)

            inv_balance, _ = InvestorBalance.objects.select_for_update().get_or_create(
                investor=investor,
                token=token,
                defaults={'amount': Decimal('0'), 'invested_sum': Decimal('0')}
            )

            balance.amount -= amount
            balance.save()

            inv_balance.amount += amount
            inv_balance.invested_sum += total
            inv_balance.save()

            label.cash_balance += total
            label.save()
            investor.cash_balance -= total
            investor.save()

            deal = DealLabelInvestor.objects.create(
                token=token,
                label=label,
                investor=investor,
                amount=amount,
                price_per_token=price,
            )
        return Response(DealLabelInvestorSerializer(deal).data, status=status.HTTP_201_CREATED)


class LabelRequestCreateView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        serializer = LabelPurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        label = request.user.userprofile.label
        token = label.primary_token
        if token is None:
            return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
        order = TokenOrder.objects.create(
            token=token,
            issuer=token.issuer,
            label=label,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status=TokenOrder.STATUS_NEW,
            quantity=serializer.validated_data['quantity'],
            price_per_unit=serializer.validated_data['price'],
            notes=serializer.validated_data.get('comment', ''),
            created_by=request.user,
        )
        return Response(LabelOrderSerializer(order).data, status=status.HTTP_201_CREATED)


class LabelRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        statuses = [
            TokenOrder.STATUS_NEW,
            TokenOrder.STATUS_WAIT_PAYMENT,
            TokenOrder.STATUS_APPROVED,
        ]
        orders = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status__in=statuses,
        ).select_related('token', 'issuer')
        serializer = LabelOrderSerializer(orders, many=True)
        return Response({
            'requests': serializer.data,
            'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
            'awaiting_payment': orders.filter(
                status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED]
            ).count(),
        })


class LabelDemandRecommendationView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        token = label.primary_token
        snapshot = LabelPortalView._build_demand_snapshot(label, token)
        if token:
            pending_requests = TokenOrder.objects.filter(
                label=label,
                token=token,
                order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                status=TokenOrder.STATUS_NEW,
            ).count()
        else:
            pending_requests = 0
        snapshot['pending_requests'] = pending_requests
        return Response(snapshot)


class LabelRequestActionView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request, pk, action):
        label = request.user.userprofile.label
        order = get_object_or_404(
            TokenOrder.objects.select_related('token', 'issuer'),
            pk=pk,
            label=label,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
        )
        if action == 'cancel':
            if order.status not in (TokenOrder.STATUS_NEW, TokenOrder.STATUS_APPROVED):
                return Response({'detail': 'Нельзя отменить завершённый запрос'}, status=status.HTTP_400_BAD_REQUEST)
            order.status = TokenOrder.STATUS_REJECTED
            order.processed_at = timezone.now()
            order.save(update_fields=['status', 'processed_at'])
            return Response({'detail': 'request cancelled'})

        if action != 'pay':
            return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)

        if order.status not in (TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED):
            return Response({'detail': 'Запрос пока не подтверждён эмитентом'}, status=status.HTTP_400_BAD_REQUEST)

        if not label.primary_token:
            return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
        if order.token_id and order.token_id != label.primary_token_id:
            return Response({'detail': 'Заявка относится к другому токену'}, status=status.HTTP_400_BAD_REQUEST)

        payment_method = request.data.get('payment_method')
        valid_methods = {choice[0] for choice in TokenOrder.PAYMENT_METHOD_CHOICES}
        if payment_method not in valid_methods:
            return Response({'detail': 'Укажите способ оплаты'}, status=status.HTTP_400_BAD_REQUEST)
        payment_reference = request.data.get('payment_reference', '')

        token = order.token
        issuer = order.issuer
        amount = order.quantity or Decimal('0')
        price = order.price_per_unit or Decimal('0')
        total = amount * price

        try:
            with transaction.atomic():
                token_locked = Token.objects.select_for_update().get(pk=token.pk)
                label_locked = Label.objects.select_for_update().get(pk=label.pk)
                issuer_locked = None
                if issuer:
                    issuer_locked = Issuer.objects.select_for_update().get(pk=issuer.pk)
                balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                    label=label_locked,
                    token=token_locked,
                    defaults={'amount': Decimal('0')},
                )
                if token_locked.max_supply and token_locked.total_minted + amount > token_locked.max_supply:
                    raise ValueError('Превышен лимит эмиссии токена')
                if label_locked.cash_balance < total:
                    raise ValueError('Недостаточно средств на счёте лейбла')

                token_locked.total_minted += amount
                token_locked.price = price
                token_locked.save(update_fields=['total_minted', 'price'])

                label_locked.cash_balance -= total
                label_locked.save(update_fields=['cash_balance'])

                if issuer_locked:
                    issuer_locked.cash_balance += total
                    issuer_locked.save(update_fields=['cash_balance'])

                balance.amount += amount
                balance.save(update_fields=['amount', 'updated_at'])

                deal = DealEmitterLabel.objects.create(
                    token=token_locked,
                    emitter=issuer_locked or issuer,
                    label=label_locked,
                    amount=amount,
                    price_per_token=price,
                )

                order.status = TokenOrder.STATUS_FILLED
                order.processed_at = timezone.now()
                order.reserved_amount = Decimal('0')
                order.payment_method = payment_method
                order.payment_reference = payment_reference
                order.paid_at = timezone.now()
                order.save(update_fields=['status', 'processed_at', 'reserved_amount', 'payment_method', 'payment_reference', 'paid_at'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'detail': 'payment completed', 'deal_id': deal.id})




class LabelDealsView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        deals = DealLabelInvestor.objects.filter(label=label).select_related('token', 'investor').order_by('-created_at')
        serializer = DealLabelInvestorSerializer(deals, many=True)
        return Response({'deals': serializer.data})


class LabelDealsExportView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        deals = DealLabelInvestor.objects.filter(label=label).select_related('token', 'investor')
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(['id', 'token', 'investor', 'quantity', 'price', 'created_at'])
        for deal in deals:
            writer.writerow([
                deal.id,
                deal.token.symbol if deal.token else '',
                deal.investor.name if deal.investor else '',
                deal.amount,
                deal.price_per_token,
                deal.created_at.isoformat(),
            ])
        response = HttpResponse(buffer.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="label_deals.csv"'
        return response

class LabelDealsImportView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        profile = getattr(request.user, 'userprofile', None)
        label = getattr(profile, 'label', None)
        if not label:
            return Response({'detail': 'label profile required'}, status=status.HTTP_400_BAD_REQUEST)

        upload = request.FILES.get('file')
        if not upload:
            return Response({'detail': 'CSV file is required as "file"'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            content = upload.read().decode('utf-8-sig')
        except UnicodeDecodeError:
            return Response({'detail': 'invalid CSV encoding, expected UTF-8'}, status=status.HTTP_400_BAD_REQUEST)

        reader = csv.DictReader(io.StringIO(content))
        required = {'token_id', 'investor_id', 'amount', 'price_per_token'}
        if not reader.fieldnames or not required.issubset({name.strip() for name in reader.fieldnames}):
            return Response(
                {'detail': 'required headers: token_id, investor_id, amount, price_per_token'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        imported = 0
        errors = []
        for idx, row in enumerate(reader, start=2):
            try:
                token = Token.objects.get(pk=int(row.get('token_id')))
                investor = Investor.objects.get(pk=int(row.get('investor_id')))
                amount = Decimal(str(row.get('amount')))
                price = Decimal(str(row.get('price_per_token')))
                if amount <= 0 or price <= 0:
                    raise ValueError('amount and price_per_token must be > 0')
                label.sell_to_investor(token, investor, amount, price)
                imported += 1
            except Exception as exc:
                errors.append({'line': idx, 'error': str(exc)})

        response_status = status.HTTP_200_OK if imported > 0 else status.HTTP_400_BAD_REQUEST
        return Response({'imported': imported, 'errors': errors}, status=response_status)

class LabelProfitView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        cost_qs = DealEmitterLabel.objects.filter(label=label).values('token__symbol').annotate(
            total_amount=models.Sum('amount'),
            total_cost=models.Sum(models.F('amount') * models.F('price_per_token')),
        )
        revenue_qs = DealLabelInvestor.objects.filter(label=label).values('token__symbol').annotate(
            total_amount=models.Sum('amount'),
            total_revenue=models.Sum(models.F('amount') * models.F('price_per_token')),
        )
        profit_map = {entry['token__symbol']: entry for entry in cost_qs}
        for entry in revenue_qs:
            symbol = entry['token__symbol']
            item = profit_map.setdefault(symbol, {'token__symbol': symbol, 'total_amount': Decimal('0'), 'total_cost': Decimal('0')})
            item['total_revenue'] = entry['total_revenue'] or Decimal('0')

        payload = []
        for symbol, data in profit_map.items():
            cost = data.get('total_cost') or Decimal('0')
            revenue = data.get('total_revenue') or Decimal('0')
            payload.append({
                'token': symbol,
                'cost': float(cost),
                'revenue': float(revenue),
                'profit': float(revenue - cost),
            })
        return Response({'profit': payload})


class LabelInvestorRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        orders = TokenOrder.objects.filter(
            label=label,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
            status__in=[
                TokenOrder.STATUS_NEW,
                TokenOrder.STATUS_APPROVED,
                TokenOrder.STATUS_WAIT_PAYMENT,
            ],
        ).select_related('token', 'investor').order_by('-created_at')
        balances = (
            LabelBalance.objects.filter(label=label, amount__gt=Decimal('0'))
            .values('token_id')
            .annotate(total=models.Sum('amount'))
        )
        balance_map = {entry['token_id']: entry['total'] or Decimal('0') for entry in balances}
        serializer = LabelInvestorOrderSerializer(orders, many=True, context={'balance_map': balance_map})
        return Response({
            'requests': serializer.data,
            'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
            'awaiting_payment': orders.filter(
                status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT]
            ).count(),
        })


class LabelInvestorRequestActionView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request, pk, action):
        label = request.user.userprofile.label
        order = get_object_or_404(

            TokenOrder.objects.select_related('token', 'investor'),

            pk=pk,

            label=label,

            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,

        )

        if action not in ['approve', 'reject']:

            return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)



        if action == 'reject':

            with transaction.atomic():
                if order.status in (TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT) and order.reserved_amount:
                    balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                        label=label,
                        token=order.token,
                        defaults={'amount': Decimal('0')},
                    )
                    balance.amount += order.reserved_amount
                    balance.save(update_fields=['amount', 'updated_at'])
                    order.reserved_amount = Decimal('0')

                order.status = TokenOrder.STATUS_REJECTED

                order.processed_at = timezone.now()

                order.save(update_fields=['status', 'processed_at', 'reserved_amount'])

            return Response({'detail': 'request rejected'})



        if order.status != TokenOrder.STATUS_NEW:
            return Response({'detail': '?????? ??? ?????????'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                    label=label,
                    token=order.token,
                    defaults={'amount': Decimal('0')},
                )

                if balance.amount < order.quantity:
                    raise ValueError('???????????? ??????? ?? ??????? ??? ????????????? ??????')

                balance.amount -= order.quantity
                balance.save(update_fields=['amount', 'updated_at'])
                order.status = TokenOrder.STATUS_APPROVED
                order.processed_at = timezone.now()
                order.reserved_amount = order.quantity
                order.save(update_fields=['status', 'processed_at', 'reserved_amount'])

        except ValueError as exc:

            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({'detail': 'request approved'})


class LabelIndexDataView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        date_from = _parse_report_date(request.query_params.get('date_from'))
        date_to = _parse_report_date(request.query_params.get('date_to'))

        deals = DealLabelInvestor.objects.filter(label=label)
        if date_from:
            deals = deals.filter(created_at__date__gte=date_from)
        if date_to:
            deals = deals.filter(created_at__date__lte=date_to)
        deals = deals.order_by('created_at')

        history = []
        total_qty = Decimal('0')
        total_cost = Decimal('0')
        for deal in deals:
            qty = deal.amount or Decimal('0')
            total_qty += qty
            total_cost += qty * (deal.price_per_token or Decimal('0'))
            price = total_cost / total_qty if total_qty else Decimal('0')
            history.append({
                'timestamp': deal.created_at.isoformat(),
                'price': float(price),
            })

        if request.query_params.get('export') == 'csv':
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            writer.writerow(['timestamp', 'index_price'])
            for point in history:
                writer.writerow([point['timestamp'], point['price']])
            response = HttpResponse(buffer.getvalue(), content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="label_index.csv"'
            return response

        return Response({'history': history})


class LabelHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        entries = []
        label_deals = DealLabelInvestor.objects.filter(label=label).order_by('-created_at')[:10]
        for deal in label_deals:
            entries.append({
                'timestamp': deal.created_at,
                'event_type': 'sell',
                'description': f"{deal.token.symbol} → {deal.investor.name}",
                'amount': deal.amount * deal.price_per_token,
            })
        emitter_deals = DealEmitterLabel.objects.filter(label=label).order_by('-created_at')[:10]
        for deal in emitter_deals:
            entries.append({
                'timestamp': deal.created_at,
                'event_type': 'buy',
                'description': f"{deal.token.symbol} от {deal.emitter.name}",
                'amount': deal.amount * deal.price_per_token,
            })
        entries = sorted(entries, key=lambda x: x['timestamp'], reverse=True)[:20]
        serializer = LabelHistorySerializer(entries, many=True)
        return Response({'history': serializer.data})


class LabelNewsView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        label = request.user.userprofile.label
        issuer_ids = LabelBalance.objects.filter(label=label).values_list('token__issuer_id', flat=True)
        announcements = Announcement.objects.filter(
            models.Q(audience=Announcement.AUDIENCE_ALL) |
            models.Q(audience=Announcement.AUDIENCE_LABEL)
        )
        if issuer_ids:
            announcements = announcements.filter(issuer_id__in=issuer_ids)
        announcements = announcements.order_by('-created_at')[:10]
        serializer = AnnouncementSerializer(announcements, many=True)
        return Response({'news': serializer.data})


class LabelProfileUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def post(self, request):
        label = request.user.userprofile.label
        serializer = LabelProfileSerializer(label, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'profile updated', 'label': serializer.data})


class InvestorRequestCreateView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def post(self, request):
        serializer = InvestorPurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = request.user.userprofile
        investor = profile.investor
        label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
        token = label.primary_token
        if token is None:
            return Response({'detail': 'У выбранного лейбла нет назначенного токена'}, status=status.HTTP_400_BAD_REQUEST)
        order = TokenOrder.objects.create(
            token=token,
            issuer=token.issuer,
            label=label,
            investor=investor,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
            status=TokenOrder.STATUS_NEW,
            quantity=serializer.validated_data['quantity'],
            price_per_unit=serializer.validated_data['price'],
            investment_amount=serializer.validated_data.get('investment_amount'),
            investment_term_days=serializer.validated_data.get('investment_term_days'),
            notes=serializer.validated_data.get('comment', ''),
            created_by=request.user,
        )
        return Response({'detail': 'request created', 'order_id': order.id}, status=status.HTTP_201_CREATED)


class LabelProfitAPIView(LabelProfitView):
    """Deprecated alias for backward compatibility."""
    pass


class InvestorRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        investor = request.user.userprofile.investor
        orders = TokenOrder.objects.filter(
            investor=investor,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
        ).select_related('token', 'label').order_by('-created_at')
        serializer = InvestorOrderSerializer(orders, many=True)
        return Response({
            'requests': serializer.data,
            'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
            'awaiting_payment': orders.filter(status=TokenOrder.STATUS_APPROVED).count(),
        })


class InvestorRequestExecuteView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def post(self, request, pk):
        investor_profile = request.user.userprofile
        investor = investor_profile.investor
        order = get_object_or_404(
            TokenOrder.objects.select_related('token', 'label', 'investor'),
            pk=pk,
            investor=investor,
            order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
        )
        if order.status != TokenOrder.STATUS_APPROVED:
            return Response({'detail': 'Заявка ещё не подтверждена лейблом'}, status=status.HTTP_400_BAD_REQUEST)
        if not order.label:
            return Response({'detail': 'Не указан лейбл для сделки'}, status=status.HTTP_400_BAD_REQUEST)
        total = (order.quantity or Decimal('0')) * (order.price_per_unit or Decimal('0'))
        try:
            with transaction.atomic():
                investor_locked = Investor.objects.select_for_update().get(pk=investor.pk)
                label_locked = Label.objects.select_for_update().get(pk=order.label.pk)
                if investor_locked.cash_balance < total:
                    raise ValueError('Недостаточно средств у инвестора')
                inv_balance, _ = InvestorBalance.objects.select_for_update().get_or_create(
                    investor=investor_locked,
                    token=order.token,
                    defaults={'amount': Decimal('0'), 'invested_sum': Decimal('0')},
                )
                investor_locked.cash_balance -= total
                investor_locked.save(update_fields=['cash_balance'])
                label_locked.cash_balance += total
                label_locked.save(update_fields=['cash_balance'])
                inv_balance.amount += order.quantity
                inv_balance.invested_sum += total
                inv_balance.save(update_fields=['amount', 'invested_sum', 'updated_at'])

                deal = DealLabelInvestor.objects.create(
                    token=order.token,
                    label=label_locked,
                    investor=investor_locked,
                    amount=order.quantity,
                    price_per_token=order.price_per_unit,
                )

                order.status = TokenOrder.STATUS_FILLED
                order.processed_at = timezone.now()
                order.reserved_amount = Decimal('0')
                order.save(update_fields=['status', 'processed_at', 'reserved_amount'])
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'detail': 'purchase completed', 'deal_id': deal.id})


class InvestorLabelTokensView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request, label_id):
        label = get_object_or_404(Label, pk=label_id)
        token = label.primary_token
        if not token:
            return Response({'tokens': []})
        display_name = label.token_display_name or token.name
        return Response({'tokens': [{
            'id': token.id,
            'name': display_name,
            'symbol': token.symbol,
        }]})


class InvestorPortfolioView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        investor = request.user.userprofile.investor
        balances = InvestorBalance.objects.filter(investor=investor).select_related('token')
        serializer = InvestorBalanceSerializer(balances, many=True)
        return Response({
            'cash_balance': float(investor.cash_balance),
            'balances': serializer.data,
        })


class InvestorPayoutsView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        investor = request.user.userprofile.investor
        payouts = Payout.objects.filter(investor=investor).select_related('token').order_by('-created_at')
        serializer = PayoutSerializer(payouts, many=True)
        return Response({'payouts': serializer.data})


class InvestorROIView(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        investor = request.user.userprofile.investor
        date_from = _parse_report_date(request.query_params.get('date_from'))
        date_to = _parse_report_date(request.query_params.get('date_to'))

        payload = []
        balances = InvestorBalance.objects.filter(investor=investor).select_related('token')
        for balance in balances:
            invested = balance.invested_sum or Decimal('0')
            payouts_qs = Payout.objects.filter(investor=investor, token=balance.token)
            if date_from:
                payouts_qs = payouts_qs.filter(created_at__date__gte=date_from)
            if date_to:
                payouts_qs = payouts_qs.filter(created_at__date__lte=date_to)

            payouts_sum = payouts_qs.aggregate(total=models.Sum('payout_sum'))['total'] or Decimal('0')
            roi = float((payouts_sum / invested) * 100) if invested > 0 else 0.0
            payload.append({
                'token': balance.token.symbol,
                'invested_sum': float(invested),
                'payout_total': float(payouts_sum),
                'roi_percent': roi,
            })

        if request.query_params.get('export') == 'csv':
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            writer.writerow(['token', 'invested_sum', 'payout_total', 'roi_percent'])
            for row in payload:
                writer.writerow([row['token'], row['invested_sum'], row['payout_total'], row['roi_percent']])
            response = HttpResponse(buffer.getvalue(), content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="investor_roi.csv"'
            return response

        return Response({'roi': payload})


class TopLabelsView(TemplateView):
    template_name = 'tokens/top_labels.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        labels = Label.objects.all().order_by('-popularity_score', '-profitability_score', '-cash_balance')
        context['labels'] = labels
        return context


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({'detail': 'user created', 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class PasswordResetView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        new_password = serializer.plain_password or serializer.validated_data.get('new_password')
        tg_sent = False
        bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
        bot_username = getattr(settings, 'TELEGRAM_BOT_USERNAME', '@GraphBotGleb_bot')
        chat_id = (serializer.validated_data.get('telegram_chat_id') or '').strip()
        if bot_token and chat_id:
            text = (
                f'TOCKENS: пароль обновлён для {user.username}.\n'
                f'Новый пароль: {new_password}'
            )
            tg_sent = send_telegram_message(bot_token=bot_token, chat_id=chat_id, text=text)

        if not tg_sent:
            return Response(
                {
                    'detail': (
                        f'Не удалось отправить пароль в Telegram. '
                        f'Проверьте chat_id и бота {bot_username}.'
                    ),
                    'username': user.username,
                    'telegram_sent': False,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {
                'detail': 'Пароль обновлён',
                'username': user.username,
                'telegram_sent': tg_sent,
                'bot': bot_username,
            }
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, 'userprofile', None)
        data = UserSerializer(user).data
        if profile:
            data['role'] = profile.role
            data['issuer_id'] = profile.issuer_id
            data['label_id'] = profile.label_id
            data['investor_id'] = profile.investor_id
        return Response(data)


class IssuerDashboard(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        profile = request.user.userprofile
        issuer = profile.issuer
        tokens = Token.objects.filter(issuer=issuer)
        holdings = Holding.objects.filter(token__in=tokens)
        data = {
            'issuer': IssuerSerializer(issuer).data,
            'tokens': TokenSerializer(tokens, many=True).data,
            'holdings': HoldingSerializer(holdings, many=True).data,
        }
        return Response(data)


class LabelDashboard(APIView):
    permission_classes = [IsAuthenticated, IsLabel]

    def get(self, request):
        profile = request.user.userprofile
        label = profile.label
        holdings = Holding.objects.filter(label=label)
        data = {
            'label': LabelSerializer(label).data,
            'holdings': HoldingSerializer(holdings, many=True).data,
        }
        return Response(data)


class InvestorDashboard(APIView):
    permission_classes = [IsAuthenticated, IsInvestor]

    def get(self, request):
        profile = request.user.userprofile
        investor = profile.investor
        context = super().get_context_data(**kwargs)
        context.update({
            'investor': investor,
            'labels': Label.objects.all().order_by('name'),
        })
        return context


class EmitterTokenListView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        issuer = request.user.userprofile.issuer
        tokens = Token.objects.filter(issuer=issuer)
        return Response({'tokens': TokenSerializer(tokens, many=True).data})


class EmitterTokenCreateView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def post(self, request):
        serializer = TokenCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        issuer = request.user.userprofile.issuer
        data = serializer.validated_data
        token = Token.objects.create(
            issuer=issuer,
            name=data['name'],
            symbol=data['symbol'],
            description=data.get('description', ''),
            max_supply=data.get('max_supply'),
            base_price=data['base_price'],
            price=data['base_price'],
        )
        initial_amount = data.get('initial_amount') or Decimal('0')
        if initial_amount > 0:
            if token.max_supply is not None and initial_amount > token.max_supply:
                return Response({'detail': 'Initial amount exceeds max supply'}, status=status.HTTP_400_BAD_REQUEST)
            token.total_minted = initial_amount
            token.save()
            Emission.objects.create(
                token=token,
                issuer=issuer,
                amount=initial_amount,
                price_per_token=data.get('emission_price') or data['base_price'],
                comment=data.get('emission_comment', 'Initial emission'),
            )
        return Response(TokenSerializer(token).data, status=status.HTTP_201_CREATED)


class EmitterDealView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        issuer = request.user.userprofile.issuer
        deals = DealEmitterLabel.objects.filter(emitter=issuer).select_related('token', 'label').order_by('-created_at')
        serializer = DealEmitterLabelSerializer(deals, many=True)
        total = sum((d.amount or Decimal('0')) * (d.price_per_token or Decimal('0')) for d in deals)
        return Response({'deals': serializer.data, 'total_volume': float(total)})

    def post(self, request):
        serializer = EmitterDealSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        issuer = request.user.userprofile.issuer
        token = get_object_or_404(Token, pk=serializer.validated_data['token_id'], issuer=issuer)
        label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
        amount = serializer.validated_data['amount']
        price = serializer.validated_data['price_per_token']
        total = amount * price
        if token.max_supply and token.total_minted + amount > token.max_supply:
            return Response({'detail': 'Exceeds token supply'}, status=status.HTTP_400_BAD_REQUEST)
        if label.cash_balance < total:
            return Response({'detail': 'Label has insufficient funds'}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            token.total_minted += amount
            token.price = price
            token.save()

            label.cash_balance -= total
            label.save()
            issuer.cash_balance += total
            issuer.save()

            deal = DealEmitterLabel.objects.create(
                token=token,
                emitter=issuer,
                label=label,
                amount=amount,
                price_per_token=price,
            )

            balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                label=label,
                token=token,
                defaults={'amount': Decimal('0')}
            )
            balance.amount += amount
            balance.save()
        return Response(DealEmitterLabelSerializer(deal).data, status=status.HTTP_201_CREATED)


class EmitterLabelRequestListView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        issuer = request.user.userprofile.issuer
        orders = TokenOrder.objects.filter(
            issuer=issuer,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status__in=[TokenOrder.STATUS_NEW, TokenOrder.STATUS_WAIT_PAYMENT],
        ).select_related('token', 'label').order_by('-created_at')
        serializer = EmitterLabelOrderSerializer(orders, many=True)
        return Response({
            'requests': serializer.data,
            'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
            'awaiting_payment': orders.filter(status=TokenOrder.STATUS_WAIT_PAYMENT).count(),
        })


class EmitterLabelRequestActionView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def post(self, request, pk, action):
        issuer = request.user.userprofile.issuer
        order = get_object_or_404(
            TokenOrder.objects.select_related('token', 'label'),
            pk=pk,
            issuer=issuer,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
        )
        if order.status in [TokenOrder.STATUS_REJECTED, TokenOrder.STATUS_FILLED]:
            return Response({'detail': 'Заявка уже обработана'}, status=status.HTTP_400_BAD_REQUEST)

        if action == 'reject':
            order.status = TokenOrder.STATUS_REJECTED
            order.processed_at = timezone.now()
            order.save(update_fields=['status', 'processed_at'])
            return Response({'detail': 'request rejected'})

        if action != 'approve':
            return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)

        if order.status != TokenOrder.STATUS_NEW:
            return Response({'detail': 'Запрос уже подтверждён'}, status=status.HTTP_400_BAD_REQUEST)

        order.status = TokenOrder.STATUS_WAIT_PAYMENT
        order.processed_at = timezone.now()
        order.save(update_fields=['status', 'processed_at'])
        return Response({'detail': 'request approved'})


class EmitterLabelRequestCounterView(APIView):
    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        issuer = request.user.userprofile.issuer
        pending = TokenOrder.objects.filter(
            issuer=issuer,
            order_type=TokenOrder.TYPE_LABEL_PURCHASE,
            status=TokenOrder.STATUS_NEW,
        ).count()
        return Response({'pending': pending})


class BaseIndexView(APIView):
    """График базовой цены токена эмитента."""

    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        profile = request.user.userprofile
        issuer = profile.issuer
        date_from = _parse_report_date(request.query_params.get('date_from'))
        date_to = _parse_report_date(request.query_params.get('date_to'))

        deals = DealEmitterLabel.objects.filter(token__issuer=issuer)
        if date_from:
            deals = deals.filter(created_at__date__gte=date_from)
        if date_to:
            deals = deals.filter(created_at__date__lte=date_to)
        deals = deals.select_related('token').order_by('created_at')

        history = []
        total_quantity = Decimal('0')
        total_revenue = Decimal('0')
        for deal in deals:
            qty = deal.amount or Decimal('0')
            price = deal.price_per_token or Decimal('0')
            total_quantity += qty
            total_revenue += qty * price
            if total_quantity > 0:
                index_price = total_revenue / total_quantity
            else:
                index_price = Decimal('0')
            history.append({
                'timestamp': deal.created_at,
                'price': index_price.quantize(Decimal('0.00000001')),
            })

        if not history:
            token = Token.objects.filter(issuer=issuer).order_by('created_at').first()
            fallback_price = token.price if token else Decimal('0')
            fallback_timestamp = token.created_at if token else timezone.now()
            history.append({
                'timestamp': fallback_timestamp,
                'price': fallback_price or Decimal('0'),
            })

        if request.query_params.get('export') == 'csv':
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            writer.writerow(['timestamp', 'base_index_price'])
            for point in history:
                writer.writerow([point['timestamp'].isoformat(), float(point['price'])])
            response = HttpResponse(buffer.getvalue(), content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="emitter_base_index.csv"'
            return response

        payload = {
            'history': [
                {
                    'timestamp': point['timestamp'].isoformat(),
                    'price': float(point['price']),
                }
                for point in history
            ]
        }
        return Response(payload)


class LabelIndexView(APIView):
    """Средневзвешенная цена покупок для каждого лейбла."""

    permission_classes = [IsAuthenticated, IsIssuer]

    def get(self, request):
        profile = request.user.userprofile
        issuer = profile.issuer

        orders = (
            TokenOrder.objects.filter(
                token__issuer=issuer,
                order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                label__isnull=False,
            )
            .select_related('label')
            .order_by('label_id', 'created_at')
        )

        label_map = {}
        for order in orders:
            label_id = order.label_id
            entry = label_map.setdefault(label_id, {
                'label_id': label_id,
                'label_name': order.label.name if order.label else '—',
                'history': [],
                'total_qty': Decimal('0'),
                'total_rev': Decimal('0'),
            })
            qty = order.quantity or Decimal('0')
            price = order.price_per_unit or Decimal('0')
            entry['total_qty'] += qty
            entry['total_rev'] += qty * price
            if entry['total_qty'] > 0:
                index_price = entry['total_rev'] / entry['total_qty']
            else:
                index_price = Decimal('0')
            entry['history'].append({
                'timestamp': order.created_at,
                'price': index_price.quantize(Decimal('0.00000001')),
            })

        labels_payload = []
        for label_id, data in label_map.items():
            labels_payload.append({
                'label_id': label_id,
                'label_name': data['label_name'],
                'history': [
                    {
                        'timestamp': point['timestamp'].isoformat(),
                        'price': float(point['price']),
                    }
                    for point in data['history']
                ]
            })

        labels_payload.sort(key=lambda item: item['label_name'])

        return Response({'labels': labels_payload})






class OpenAPISpecView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        spec_path = Path(settings.BASE_DIR) / 'docs' / 'openapi.yaml'
        if not spec_path.exists():
            return Response({'detail': 'OpenAPI spec not found'}, status=status.HTTP_404_NOT_FOUND)
        return FileResponse(spec_path.open('rb'), content_type='application/yaml')


class SwaggerDocsView(TemplateView):
    template_name = 'tokens/swagger_docs.html'








