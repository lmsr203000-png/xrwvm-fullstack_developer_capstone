# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.contrib.auth.models import User
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib.auth import logout
# from django.contrib import messages
# from datetime import datetime

from django.http import JsonResponse
from django.contrib.auth import login, authenticate
import logging
import json
from django.views.decorators.csrf import csrf_exempt
# from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.

# Create a `login_request` view to handle sign in request
@csrf_exempt
def login_user(request):
    # Get username and password from request.POST dictionary
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # Try to check if provide credential can be authenticated
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        # If user is valid, call login method to login current user
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)

# Create a `logout_request` view to handle sign out request
# def logout_request(request):
# ...

# Create a `registration` view to handle sign up request
# @csrf_exempt
# def registration(request):
# ...

# # Update the `get_dealerships` view to render the index page with
# a list of dealerships
# def get_dealerships(request):
# ...

# Create a `get_dealer_reviews` view to render the reviews of a dealer
# def get_dealer_reviews(request,dealer_id):
# ...

# Create a `get_dealer_details` view to render the dealer details
# def get_dealer_details(request, dealer_id):
# ...

# Create a `add_review` view to submit a review
# def add_review(request):
# ...


from django.contrib.auth import logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST

@require_POST
def registration(request):
    try:
        data = json.loads(request.body)
        username = data["userName"].strip()
        password = data["password"]
        if not username or not password:
            return JsonResponse({"error": "Username and password are required"}, status=400)
        if User.objects.filter(username=username).exists():
            return JsonResponse({"userName": username, "error": "Already Registered"})
        user = User.objects.create_user(username=username, password=password, first_name=data.get("firstName", ""), last_name=data.get("lastName", ""), email=data.get("email", ""))
        login(request, user)
        return JsonResponse({"userName": username, "status": "Authenticated"})
    except (KeyError, ValueError, TypeError):
        return JsonResponse({"error": "Invalid request"}, status=400)

def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})

from .restapis import get_request, analyze_review_sentiments, post_review
from urllib.parse import quote
import requests

def get_dealerships(request, state='All'):
    endpoint = '/fetchDealers' if state == 'All' else '/fetchDealers/' + quote(state, safe='')
    try:
        return JsonResponse({'status': 200, 'dealers': get_request(endpoint)})
    except requests.RequestException:
        return JsonResponse({'status': 503, 'message': 'Dealership service unavailable'}, status=503)

def get_dealer_details(request, dealer_id):
    try:
        return JsonResponse({'status': 200, 'dealer': [get_request('/fetchDealer/' + str(dealer_id))]})
    except requests.RequestException:
        return JsonResponse({'status': 503, 'message': 'Dealership service unavailable'}, status=503)

def get_dealer_reviews(request, dealer_id):
    try:
        reviews = get_request('/fetchReviews/dealer/' + str(dealer_id))
        for review in reviews:
            try:
                review['sentiment'] = analyze_review_sentiments(review.get('review', '')).get('sentiment')
            except requests.RequestException:
                review['sentiment'] = None
        return JsonResponse({'status': 200, 'reviews': reviews})
    except requests.RequestException:
        return JsonResponse({'status': 503, 'message': 'Review service unavailable'}, status=503)

@require_POST
def add_review(request):
    if request.user.is_anonymous:
        return JsonResponse({'status': 403, 'message': 'Unauthorized'}, status=403)
    try:
        data = json.loads(request.body)
        post_review(data)
        return JsonResponse({'status': 200})
    except (ValueError, TypeError):
        return JsonResponse({'status': 400, 'message': 'Invalid review'}, status=400)
    except requests.RequestException:
        return JsonResponse({'status': 503, 'message': 'Review service unavailable'}, status=503)


def get_cars(request):
    from .models import CarModel
    cars = [{'CarMake': car.car_make.name, 'CarModel': car.name} for car in CarModel.objects.select_related('car_make').all()]
    return JsonResponse({'CarModels': cars})
