from django.urls import path
from django.contrib.auth import views as auth
from market import gateway, views as v

urlpatterns = [
    path("", v.home, name="home"),
    path("login/", auth.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", v.register, name="register"),
    path("dashboard/", v.dashboard, name="dashboard"),
    path("cart/", v.cart, name="cart"),
    path("cart/update/", v.cart_update, name="cart_update"),
    path("checkout/", v.place, name="checkout"),
    path("wallet/gateway/", gateway.begin, name="gateway_begin"),
    path("wallet/gateway/webhook/", gateway.webhook, name="gateway_webhook"),
    path("wallet/top-up/", v.wallet_topup, name="wallet_topup"),
    path("orders/<int:pk>/", v.detail, name="detail"),
    path("orders/<int:pk>/status/", v.order_status, name="order_status"),
    path("orders/<int:pk>/action/", v.action, name="action"),
    path("orders/<int:pk>/prescription/", v.prescription, name="prescription"),
    path("orders/<int:pk>/review/", v.rate, name="rate"),
    path("inventory/", v.inventory, name="inventory"),
    path("store/<int:pk>/approve/", v.approve, name="approve"),
    path("health/", v.health, name="health"),
]
