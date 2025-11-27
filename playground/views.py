from django.shortcuts import render
from django.core.exceptions import ObjectDoesNotExist
from django.http import HttpResponse
from django.db.models import Q , F
from store.models import Product , OrderItem
# Create your views here.
# request -> response
# request handler
# action 


def say_hello(request):
   queryset = Product.objects.select_related('collection').all()
    

   return render(request, 'hello.html', {'name': 'Sanjay','products': list(queryset)})