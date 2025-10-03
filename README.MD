# Nahanak

A Django-based web application for user account management, profile handling, and media uploads. This project is structured for easy development and deployment using Docker.

## Features
- User registration, login, and profile management
- Avatar upload and media storage
- Admin interface for managing users
- Custom template tags
- Environment-specific settings (dev, prod)
- Static and media file handling

## Project Structure
```
accounts/         # Django app for user accounts
media/            # Uploaded user avatars
nahanak/          # Django project settings and configuration
static/           # Static assets (CSS, JS, images)
templates/        # HTML templates
manage.py         # Django management script
requirements.txt  # Python dependencies
docker-compose.yml# Docker configuration
db.sqlite3        # SQLite database
```

## Getting Started

### Prerequisites
- Python 3.10+
- Docker (optional, for containerized deployment)

### Installation
1. Clone the repository:
   ```sh
   git clone https://github.com/yourusername/nahanak.git
   cd nahanak
   ```
2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```sh
   python manage.py migrate
   ```
4. Create a superuser:
   ```sh
   python manage.py createsuperuser
   ```
5. Start the development server:
   ```sh
   python manage.py runserver
   ```

### Using Docker
1. Build and start containers:
   ```sh
   docker-compose up --build
   ```

## Usage
- Access the app at `http://localhost:8000/`
- Admin interface at `http://localhost:8000/admin/`

## Folder Details
- `accounts/`: Models, views, forms, migrations for user management
- `media/`: User-uploaded files (avatars)
- `nahanak/`: Project settings, URLs, WSGI/ASGI
- `static/`: Static files for frontend
- `templates/`: HTML templates for all pages

## Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## License
This project is licensed under the MIT License.

## Contact
For questions or support, open an issue or contact the maintainer at p.parhami@gmail.com.
