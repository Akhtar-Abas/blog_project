from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import views


urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path('verify/', views.verify_otp, name='verify_otp'),
    path("login/", views.login, name="login"),
    path("upload/", views.upload_blog, name="upload_blog"),
    path("blogs/", views.list_blog, name="list_blog"),
    path("like/<int:blog_id>/", views.like, name="like"),
    path("comment/<int:blog_id>/", views.comment, name="comment"),
    path("share/<int:blog_id>/", views.share, name="share"),
    path('blog/<int:blog_id>/', views.get_blog_detail, name='blog-detail'),
  #profile
    path('profile/create-update/', views.create_or_update_profile, name='update_profile'),
    path('profile/get/', views.get_profile, name='get_profile'),
    path('profile/delete/', views.delete_profile_info, name='delete_profile'),

]
