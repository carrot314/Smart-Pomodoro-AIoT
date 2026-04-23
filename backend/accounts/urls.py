from django.urls import path

from accounts import views

app_name = "accounts"
urlpatterns = [
    path('register/', views.UserRegister.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('users/', views.UserList.as_view(), name='user-list'),
    path('users/<str:user_id>/', views.UserDetail.as_view(), name='user-detail'),
    path('users/check/<str:user_id_or_email>/', views.UserIsActive.as_view(), name='user-check'),
    path('password/forgot/', views.ForgotPasswordView.as_view(), name='password-forgot'),
]
