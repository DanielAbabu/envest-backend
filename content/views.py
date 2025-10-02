from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Content
from .forms import ContentForm
from .serializers import ContentSerializer
import requests
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
from googleapiclient.discovery import build
from google.oauth2 import service_account

# Registration form (handles POST requests)
@csrf_exempt
def registration_form(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  # Parse JSON data from the request body
            name = data.get('name')
            email = data.get('email')
            interest = data.get('interest', 'General')
            message = data.get('message', '')

            if not name or not email:
                return JsonResponse({'error': 'Name and email are required'}, status=400)

            # Load credentials from the JSON file
            credentials = service_account.Credentials.from_service_account_file(
                'service_account.json',  # Update this path if you placed the file elsewhere
                scopes=["https://www.googleapis.com/auth/spreadsheets"]
            )

            # Build the Sheets service
            service = build("sheets", "v4", credentials=credentials)

            spreadsheet_id = '13X0RbE5sg4V31MrMSEAk2lwiO8oR7GoH5XwAhqIxb0E'  # Hardcode or load from env if preferred

            # Prepare the values to append
            values = [[datetime.now().isoformat(), name, email, interest, message]]
            body = {"values": values}

            # Append to the sheet
            result = service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id,
                range="Sheet1!A:E",
                valueInputOption="RAW",
                body=body
            ).execute()

            return JsonResponse({'success': True}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
        except Exception as err:
            print(f"Error writing to Google Sheet: {err}")
            return JsonResponse({'error': 'Failed to save to Google Sheet'}, status=500)

    return JsonResponse({'success': False, 'error': 'Invalid HTTP method'}, status=405)

# List all content (returns JSON response)
def content_list(request):
    contents = Content.objects.all().order_by('-created_at')
    serializer = ContentSerializer(contents, many=True)
    return JsonResponse(serializer.data, safe=False)

# Retrieve a single content item (returns JSON response)
def content_detail(request, id):
    content = get_object_or_404(Content, id=id)
    serializer = ContentSerializer(content)
    return JsonResponse(serializer.data, safe=False)


@csrf_exempt
def content_create(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  # Parse JSON data from the request body
            serializer = ContentSerializer(data=data)
            if serializer.is_valid():
                content = serializer.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Content created successfully!',
                    'content': serializer.data
                }, status=201)
            else:
                return JsonResponse({'success': False, 'errors': serializer.errors}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid HTTP method'}, status=405)

@csrf_exempt
def content_update(request, id):
    content = get_object_or_404(Content, id=id)
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  # Parse JSON data from the request body
            serializer = ContentSerializer(content, data=data, partial=True)  # Allow partial updates
            if serializer.is_valid():
                updated_content = serializer.save()
                return JsonResponse({
                    'success': True,
                    'message': 'Content updated successfully!',
                    'content': serializer.data
                }, status=200)
            else:
                return JsonResponse({'success': False, 'errors': serializer.errors}, status=400)
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    return JsonResponse({'success': False, 'error': 'Invalid HTTP method'}, status=405)

@csrf_exempt
def content_delete(request, id):
    content = get_object_or_404(Content, id=id)
    if request.method == 'POST':
        content.delete()
        return JsonResponse({'success': True, 'message': 'Content deleted successfully!'}, status=200)
    return JsonResponse({'success': False, 'error': 'Invalid HTTP method'}, status=405)