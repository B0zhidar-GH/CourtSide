"""
URL configuration for courtside project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
#from django.http import HttpResponse
from django.urls import path, include

import tournaments

'''def test_500(request):
    raise Exception("Temporary 500 error test")'''

urlpatterns = [


    #path('test-500/', test_500),''''''


    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', include('tournaments.urls')),
    path('', include('matches.urls')),
    path('rankings/', include('rankings.urls')),
    path('community/', include('community.urls')),
    path('api/', include('tournaments.api_urls')),
    path('notifications/', include('notifications.urls'))
]
