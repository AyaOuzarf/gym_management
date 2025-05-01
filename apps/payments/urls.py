from django.urls import path
from . import views

urlpatterns = [
    path('create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),
    path('success/', views.success_view, name='success'),
    path('cancel/', views.cancel, name='cancel'),
    path('checkout/', views.checkout, name='checkout'),  # optionnel si tu veux une page checkout dédiée
    path('', views.HomePageView.as_view(), name='home'),
    path('config/', views.stripe_config),  # nouveau endpoint
]
