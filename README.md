# Inkflow Publisher

Inkflow Publisher is a Django-based content management system (CMS) built to support digital publishing and demonstrate practical backend software engineering principles.

The platform provides article management and editorial workflows alongside user management and internal employment administration functionality. The project emphasizes maintainable application structure, database consistency, reusable components, and separation of business logic.

## Features

### Content management
- Create, edit, and manage articles.
- Organize articles using categories.
- Support article drafts and publishing states.
- Manage featured articles and featured images.
- Maintain article publication and review information.
- Rich-text editing through TinyMCE.

### Editorial workflow
- Review, approve, reject, publish, and retract articles.
- Track article review status.
- Allow users to report articles.
- Record report reasons and descriptions.
- Track the resolution of submitted reports.

### User management
- Custom Django user model.
- User authentication.
- User profiles and onboarding status.
- Newsletter subscription management.

### Employment administration
- Manage departments and job definitions.
- Maintain employee records and employment details.
- Associate employees with roles and managers.
- Store employee profile information.
- Support internal notifications and company events.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python 3.12, Django 6.0.6 |
| API framework dependency | Django REST Framework |
| Database | PostgreSQL |
| Database adapter | Psycopg 3 |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| Rich-text editor | Django TinyMCE |
| Image processing | Pillow |
| Configuration | python-dotenv |
| Dependency management | pip and Pipenv |
| Version control | Git and GitHub |

## Key Project Structure

```text
publishing-cms/
├── articles/       # Articles, categories and reporting
├── config/         # Django project configuration
├── employment/     # Employment and employee administration
├── job/            # Departments and job definitions
├── people/         # Custom user model and user functionality
├── static/         # Project static assets
├── templates/      # Shared Django templates
├── manage.py
├── requirements.txt
├── Pipfile
├── Pipfile.lock
├── README.md
└── .gitignore
```

## Requirements

Before setting up the project, install:

- Python 3.12
- PostgreSQL
- Git

The project uses environment variables for sensitive settings and database connection details. These values should not be committed to version control.

## Environment Configuration

Inkflow uses environment variables to manage application settings and database credentials. These variables are stored in a `.env` file in the project root, alongside `manage.py`.

### 1. Create the Environment File

Copy `.env.example` and rename the copy to `.env`.

Update the values to match your local development environment.

### 2. Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django's secret key. Keep it private. |
| `DEBUG` | Enables or disables Django debugging. |
| `ENVIRONMENT` | Identifies the current environment: `development` or `production`. |
| `ALLOWED_HOSTS` | Comma-separated list of permitted hostnames. |
| `DB_NAME` | PostgreSQL database name. |
| `DB_USER` | PostgreSQL database username. |
| `DB_PASSWORD` | PostgreSQL database password. |
| `DB_HOST` | PostgreSQL database host. |
| `DB_PORT` | PostgreSQL database port. |

### 3. Environment Configuration Rules

**Development**
- Set `ENVIRONMENT=development`.
- Set `DEBUG=True` during local development.
- Configure `ALLOWED_HOSTS` for local access.

**Production**

Production security settings, including secure cookies, HTTPS redirection and HSTS, are enabled automatically when ENVIRONMENT=production.

- Set `ENVIRONMENT=production`.
- Set `DEBUG=False`.
- Configure the appropriate production `ALLOWED_HOSTS`.
- Use a secure, unique `SECRET_KEY`.
- Provide the correct production database credentials.

The application validates required environment variables when loading its settings. It also prevents Django from running with `DEBUG=True` in production.

### 4. Security

- Never commit your `.env` file to version control.
- Never expose your Django secret key or database credentials.
- Use `.env.example` as a configuration template. It must not contain actual credentials or secrets.
- Production secrets must be supplied securely through the production environment.

### Environment variable descriptions

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django's secret key |
| `DEBUG` | Enables or disables Django debug mode |
| `ALLOWED_HOSTS` | Comma-separated list of permitted hostnames |
| `DB_NAME` | PostgreSQL database name |
| `DB_USER` | PostgreSQL database user |
| `DB_PASSWORD` | Password for the database user |
| `DB_HOST` | Database server hostname |
| `DB_PORT` | PostgreSQL connection port |

The PostgreSQL database and database user must exist before running the application.

The `.env` file is excluded from Git through `.gitignore`. Never commit real secret keys or database credentials.

## Installation

Clone the repository:

```powershell
git clone https://github.com/Kgothatso-create/publishing-cms.git
cd publishing-cms
```

Choose one of the following dependency installation methods.

### Option 1: Standard pip installation

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install the pinned dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Option 2: Pipenv installation

If Pipenv is not installed, install it:

```powershell
python -m pip install pipenv
```

Pipenv uses `Pipfile` to define project dependencies and `Pipfile.lock` to record their resolved versions.

Install the locked dependencies:

```powershell
pipenv install --deploy
```

Run Django commands through Pipenv:

```powershell
pipenv run python manage.py migrate
pipenv run python manage.py runserver
```

Alternatively, enter the Pipenv environment:

```powershell
pipenv shell
```

Then run Django commands normally:

```powershell
python manage.py migrate
python manage.py runserver
```

Use either the pip workflow or the Pipenv workflow for a given development environment. Both dependency files are maintained in the repository.

## Database Setup

Inkflow uses PostgreSQL through Django's database backend.

After creating the PostgreSQL database and user and configuring the `.env` file, apply the database migrations:

```powershell
python manage.py migrate
```

Create an administrative account:

```powershell
python manage.py createsuperuser
```

Check the project configuration:

```powershell
python manage.py check
```

Check for model changes that have not been captured in migrations:

```powershell
python manage.py makemigrations --check --dry-run
```

## Running the Development Server

Start Django's development server:

```powershell
python manage.py runserver
```

Open the local application at:

```text
http://127.0.0.1:8000/
```

The Django administration interface is available at:

```text
http://127.0.0.1:8000/admin/
```

## Static and Media Files

The project distinguishes between static files and uploaded media.

- Static files include CSS, JavaScript, and project assets.
- Media files include user-uploaded content, such as article images.
- `STATIC_ROOT` defines the destination for collected static files.
- `MEDIA_ROOT` defines the location for uploaded media.

Before a production deployment, collect static files using:

```powershell
python manage.py collectstatic
```

Production web-server configuration must serve static and media files appropriately. Django's development server is not intended to serve production traffic.

## Deployment Considerations

The application supports environment-specific configuration through environment variables.

A production deployment requires:

- `ENVIRONMENT=production`.
- `DEBUG=False`.
- A production-specific `ALLOWED_HOSTS` value.
- A secure, unique production `SECRET_KEY`.
- Production database credentials and connectivity.
- HTTPS with secure session and CSRF cookies.
- HTTP-to-HTTPS redirection and HSTS.
- Appropriate static and media file serving.
- A suitable WSGI or ASGI application server.

The application applies different security settings depending on the configured environment. Production settings must be configured and tested separately from local development.

The production deployment environment must be configured and tested separately from local development.

## Engineering Focus

The project is developed with an emphasis on:

- Django application architecture.
- Relational database design and migrations.
- Custom user models.
- Model validation and data integrity.
- Service-oriented business logic.
- Separation of concerns.
- Environment-based configuration.
- Dependency and version management.
- Authentication and authorization.
- Maintainable and reusable code.

## Roadmap

Planned improvements may include:

- Expanded automated test coverage.
- Further API development.
- Improved editorial reporting and analytics.
- Additional publishing workflow capabilities.
- Production deployment and infrastructure improvements.
- Continuous integration and delivery.

## Author

**KP**

Python | Django | PostgreSQL | SQL | JavaScript

GitHub: https://github.com/Kgothatso-create

Building maintainable software, one project at a time.