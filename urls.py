"""Recommendationsystem URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import index
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('admin/', admin.site.urls), 
    path('page1',index.page1),
    path('aboutus',index.aboutus),
    path('register',index.register),
    path('symbased',index.symbased),
    path('random_forest_metrics',index.random_forest_metrics),
    path('',index.login),
    path('doregister',index.doregister),
    path('dologin',index.dologin),
    path('viewuser',index.viewuser),
    path('logout',index.logout),
    #path('prevpred',index.prevpred),
    path('userhome',index.userhome),
    path('naive_bayes_metrics',index.naive_bayes_metrics),
    path('decision_tree_metrics',index.decision_tree_metrics),
    path('knn_metrics',index.knn_metrics),
    path('compare',index.compare),
    path('predict_disease',index.predict_disease, name="predict_disease"),
    path('temp',index.temp),
    path('uploadimg',index.uploadimg, name="uploadimg"),
    path('temp1',index.temp1, name="temp1"),
    # path('evaluation/', model_evaluation, name='model_evaluation'),


]+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

