# blog-api

Blog-API for Django course.

## Quick start

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements/dev.txt
copy settings\.env.example settings\.env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

Admin: http://127.0.0.1:8000/admin/

Redis must be running (see [Redis and Celery](#redis-and-celery)).
## Seeding

`python manage.py seed` fills the database with fake users, categories, tags, posts and comments.

| Argument     | Default | Description                         |
|--------------|---------|-------------------------------------|
| `--users`    | `20`    | Number of users to create           |
| `--posts`    | `100`   | Number of posts to create           |
| `--comments` | `500`   | Number of comments to create        |
| `--clear`    | off     | Delete existing data before seeding |

- All seed users have the password `password123`.
- Running `seed` twice does not crash: existing categories and tags are skipped.
- `--clear` keeps superusers.

Example:

```
$ python manage.py seed --users 50 --posts 300 --comments 1500
Users:       50 created
Categories:   8 created
Tags:        20 created
Posts:      300 created
Comments:  1500 created
Done in 0.34 seconds
```
## Queries

`apps/blog/queries.py` has 50 ORM queries, one function each. The `queries` command runs them and shows the result and the number of SQL queries.

| Command                                     | What it does                                          |
|---------------------------------------------|-------------------------------------------------------|
| `python manage.py queries`                  | Runs all queries except 40–44 (they change the data)  |
| `python manage.py queries --number 31`      | Runs only query 31 (works for 40–44 too)              |
| `python manage.py queries --number 6 --sql` | Also prints the SQL that Django sent to the database  |

Example:

```
$ python manage.py queries --number 31
#31 categories_with_post_count — 1 SQL query
Career {'post_count': 16}
Python {'post_count': 15}
DevOps {'post_count': 14}
Django {'post_count': 14}
Testing {'post_count': 14}
(8 rows)

$ python manage.py queries --number 6 --sql
#6 has_drafts — 1 SQL query
SELECT 1 AS "a" FROM "blog_post" WHERE "blog_post"."status" = 'draft' LIMIT 1
True

```

Queries 40–44 change the data. Run `python manage.py seed --clear` to get fresh data.
## API

All URLs start with `/api/auths/v1/` or `/api/blog/v1/` and have no `/` at the end.

| Method   | URL                                | Who                 | What it does                                                         |
|----------|------------------------------------|---------------------|----------------------------------------------------------------------|
| `POST`   | `/api/auths/v1/users/register`     | everyone            | Creates a user                                                       |
| `POST`   | `/api/auths/v1/users/login`        | everyone            | Email + password → the user in the body, the tokens in the headers   |
| `POST`   | `/api/auths/v1/token/refresh`      | everyone            | `{"refresh": "..."}` → a new access token in the header              |
| `GET`    | `/api/auths/v1/users/me`           | logged in           | Your profile                                                         |
| `PATCH`  | `/api/auths/v1/users/me`           | logged in           | Changes your `first_name` and `last_name`                            |
| `GET`    | `/api/blog/v1/categories`          | everyone            | All categories, A → Z (cached for 10 minutes)                        |
| `GET`    | `/api/blog/v1/tags`                | everyone            | All tags, A → Z (cached for 10 minutes)                              |
| `GET`    | `/api/blog/v1/posts`               | everyone            | Published posts, newest first, 10 per page. `?category=<slug>`, `?page=2` |
| `POST`   | `/api/blog/v1/posts`               | logged in           | Creates a post                                                       |
| `GET`    | `/api/blog/v1/posts/<id>`          | everyone            | One post. A draft: only for its author                               |
| `PATCH`  | `/api/blog/v1/posts/<id>`          | the author          | Changes the post                                                     |
| `DELETE` | `/api/blog/v1/posts/<id>`          | the author or staff | Deletes the post                                                     |
| `GET`    | `/api/blog/v1/posts/<id>/comments` | everyone            | Comments of a published post, oldest first                           |
| `POST`   | `/api/blog/v1/posts/<id>/comments` | logged in           | Adds a comment. The author of the post gets an email                 |

### How to get a token

1. `POST /api/auths/v1/users/login` with `{"email": "...", "password": "..."}`. Seed users have the password `password123`.
2. The tokens are in the **response headers**: `X-Access-Token` (lives 15 minutes) and `X-Refresh-Token` (lives 1 day).
3. Send the access token in every request: `Authorization: Bearer <access token>`.
4. When it is old (`401`), send `{"refresh": "<refresh token>"}` to `POST /api/auths/v1/token/refresh`. The new access token is in the `X-Access-Token` header.

Postman: import `docs/blog-api.postman_collection.json`. After Login, put the `X-Access-Token` value into the collection variable `accessToken`.

## Redis and Celery

Redis keeps the cache of categories and tags and the queue of Celery tasks. Add the address to `settings/.env`:

```
BLOG_REDIS_URL=redis://localhost:6379/0
```

Start Redis with Docker (the first time):

```bash
docker run -d --name blog-redis -p 6379:6379 redis:7
docker exec -it blog-redis redis-cli ping    # PONG
```

After a restart of the computer: `docker start blog-redis`.

Start the Celery worker in a second terminal, next to `runserver`:

```bash
celery -A settings worker --loglevel=info              # macOS / Linux
celery -A settings worker --loglevel=info --pool=solo  # Windows
```

The worker sends an email to the author of a post when someone comments on it. Emails are only printed in the **worker** terminal (the console email backend).
## Admin

The admin uses [Django Unfold](https://unfoldadmin.com/).

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Posts with filters
![Posts with filters](docs/screenshots/posts_filters.png)

### Post edit page
![Post edit page](docs/screenshots/post_edit(wysiwyg).png)

### Users
![Users](docs/screenshots/users.png)