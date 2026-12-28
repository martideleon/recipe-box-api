# Refactor Plan for Recipe Box API

## Target Layout

```text
recipe-box/
  app/
    __init__.py          # will create the Flask app later (factory)
    config.py            # configuration: DB path, JWT secret, etc.

    auth/                # everything about users and login
      routes.py          # /register, /login endpoints
      services.py        # logic like hashing/verifying passwords, token handling
      data.py            # DB access related to users (if you have it)

    recipes/             # everything about recipes
      routes.py          # /recipes endpoints (list, add, edit, delete)
      services.py        # recipe-specific logic (ownership checks, etc.)
      data.py            # DB acce  s for recipes (queries, inserts, updates)

  wsgi.py                # entry point to run the app (`flask run` will use this)
  app.py                 # your current single-file app, for now (before refactor)
  REFACTOR_PLAN.md       # the plan file you’ll create in this lesson
```

## Acceptance List (Current Behavior)

### Auth

1. `POST /register`
   - **Purpose:** create a new user
   - **Request body example:**
     ```json
     {
       "username": "alice",
       "password": "alice-pass-123"
     }
     ```
   - **Expected status:** 201
   - **Expected response shape (example):**
     ```json
     {
       "id": 6,
       "username": "alice"
     }
     ```
   - **Auth required?** No

2. `POST /login`
   - **Purpose:** log in and get a token
   - **Request body example:**
     ```json
     {
       "username": "alice",
       "password": "alice-pass-123"
     }
     ```
   - **Expected status (valid creds):** 200
   - **Expected response shape:**
     ```json
     {
       "token": "<string>",
       "user": {
         "id": 6,
         "username": "alice"
       }
     }
     ```
   - **Auth required?** No
   - **Expected status (wrong password):** 401
   - **Expected error shape (example):**
     ```json
     {
       "error": "invalid username or password"
     }
     ```

### Recipes

3. `GET /recipes`
   - **Purpose:** list recipes
   - **Auth required?** No
   - **Expected status:** 200
   - **Expected response shape (example):**
     ```json
     [
       {
         "id": 1,
         "title": "Pasta",
         "ingredients": "Water, chicken...",
         "instructions": "Boil water...",
         "owner_id": 1
       }
     ]
     ```

4. `POST /recipes`
   - **Purpose:** create a new recipe
   - **Auth required?** Yes
   - **Request body example:**
     ```json
     {
       "title": "Soup",
       "ingredients": "Water, chicken...",
       "instructions": "Heat water..."
     }
     ```
   - **Expected status:** 201
   - **Expected response shape (example):**
     ```json
     {
       "id": 7,
       "title": "Soup",
       "ingredients": "Water, chicken...",
       "instructions": "Heat water...",
       "owner_id": 1
     }
     ```

5. `PATCH /recipes/<recipe_id>`
   - **Purpose:** modify existing recipe by `recipe_id`
   - **Auth required?** Yes
   - **Request body example (partial update):**
     ```json
     {
       "title": "New title",
       "ingredients": "New ingredients"
     }
     ```
   - **Notes:** Any combination of fields (`title`, `ingredients`, `instructions`, etc.) may be included. Omitted fields are left unchanged.
   - **Expected status (success):** 200
   - **Expected response shape (example):**
     ```json
     {
       "id": 7,
       "title": "New title",
       "ingredients": "New ingredients",
       "instructions": "Existing or updated instructions...",
       "owner_id": 1
     }
     ```

6. `DELETE /recipes/<recipe_id>`
   - **Purpose:** delete recipe by `recipe_id`
   - **Auth required?** Yes
   - **Expected status (success):** 204
   - **Response body:** empty
   - **Expected status (non-existent recipe):** 404
   - **Expected error shape (example):**
     ```json
     {
       "error": "recipe not found"
     }
     ```

## Summary

- Responsibilities in current app.py: 3
- Acceptance list items: 6