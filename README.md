# Leegality Network Route Optimization API

A Django REST Framework API for managing network nodes, edges, shortest-route queries, and route query history for the interview assignment. The Django project package is named 'leegality'.

## Why Django

Django is a solid choice when you want:

- built-in ORM support with SQLite out of the box
- clean project structure for models, views, URLs, and tests
- a framework that interviewers recognize immediately
- room to extend the assignment later with admin, auth, or more modules

This implementation uses Django REST Framework 'APIView' classes so the code stays structured, interview-friendly, and easy to extend later with serializers, authentication, and permissions.

## Folder Structure

'''text
leegality/
  settings.py
  urls.py
  wsgi.py
  asgi.py
network/
  migrations/
  algorithms.py
  models.py
  serializers.py
  urls.py
  views.py
  tests.py
manage.py
requirements.txt
README.md
'''

## API Endpoints

- 'POST /nodes'
- 'GET /nodes'
- 'DELETE /nodes/<id>'
- 'POST /edges'
- 'GET /edges'
- 'DELETE /edges/<id>'
- 'POST /routes/shortest'
- 'GET /routes/history'

## Tech Stack

- Django
- Django REST Framework
- SQLite

## Setup

'''bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
'''

## Run The Server

'''bash
python manage.py runserver
'''

The app will run at 'http://127.0.0.1:8000'.

## Run Tests

'''bash
python manage.py test
'''

## Example Requests

Create a node:

'''bash
curl -X POST http://127.0.0.1:8000/nodes ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"ServerA\"}"
'''

Create an edge:

'''bash
curl -X POST http://127.0.0.1:8000/edges ^
  -H "Content-Type: application/json" ^
  -d "{\"source\":\"ServerA\",\"destination\":\"ServerB\",\"latency\":12.5}"
'''

Find the shortest route:

'''bash
curl -X POST http://127.0.0.1:8000/routes/shortest ^
  -H "Content-Type: application/json" ^
  -d "{\"source\":\"ServerA\",\"destination\":\"ServerD\"}"
'''
