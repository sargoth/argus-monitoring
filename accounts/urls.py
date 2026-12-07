from django.urls import path, include

from accounts import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('activate/', include([
        path('resend/', views.ResendActivationEmailView.as_view(), name='resend_activation_email'),
        path('<str:token>/', views.UserActivationView.as_view(), name='activate')
    ])),
    path('register/completed/', views.UserRegistrationCompletedView.as_view(), name='registration_completed'),
    path('profile/', include([
        path('', views.UserProfileView.as_view(), name='profile'),
        path('edit/', views.UserProfileUpdateView.as_view(), name='edit_profile')
    ])),
    path('password/', include([
        path('reset/', include([
            path('', views.UserPasswordResetView.as_view(), name='password_reset'),
            path('done/', views.UserPasswordResetDoneView.as_view(), name='password_reset_done'),
            path('confirm/<str:uidb64>/<str:token>/', views.UserPasswordResetConfirmView.as_view(),
                 name='password_reset_confirm'),
            path('complete/', views.UserPasswordResetCompleteView.as_view(), name='password_reset_complete')
        ]))
    ]))
]
