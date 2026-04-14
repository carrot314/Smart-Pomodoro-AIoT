from django.urls import path

from filesmanage import views


app_name = 'filesmanage'
urlpatterns = [
    path("images/", views.ImageFileView.as_view(), name="images"),
]