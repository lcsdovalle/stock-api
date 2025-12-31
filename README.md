
# Stock API

A backend service that leverages core endpoints for creating, editing, and updating:
- Products
- Customers
- Stock operations

This also sends quotes to customers by email and WhatsApp.

![PyPI - Version](https://img.shields.io/pypi/v/django)


## Table of Contents
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Testing](#testing)
- [License](#license)

## Features
- RESTful API endpoints for CRUD operations
- Secure environment variable handling
- CORS support for multiple origins
- Integration with WhatsApp bot (Venon)
- Comprehensive unit and integration tests
- Docker support for easy deployment


## Installation

### Using uv (Recommended)

1. Clone the repository:
   ```bash
   git clone https://github.com/lcsdovalle/stock-api.git
   cd stock-api
   ```

2. Install uv (if not already installed):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. Install dependencies:
   ```bash
   uv pip install -r pyproject.toml
   ```

4. Set up environment variables:
   ```bash
   cp src/.env.example src/.env
   ```
   Edit `src/.env` with your configuration.

5. Run the migrations:
   ```bash
   cd src
   python manage.py migrate
   ```

6. Run the server:
   ```bash
   python manage.py runserver
   ```

### Using Docker

1. Build and run with Docker Compose:
   ```bash
   docker-compose up --build
   ```

## Usage

### API Endpoints
- `GET /api/v1/order/orders` - List all orders
- `POST /api/v1/order/create-order` - Create a new order
- `GET /api/v1/product/products` - List all products
- `POST /api/v1/product/products` - Create a new product
- `GET /api/v1/customer/customers` - List all customers
- `POST /api/v1/customer/customers` - Create a new customer

### Example request using `curl`:
```bash
curl -X GET http://localhost:8000/api/v1/order/orders -H "Authorization: Bearer <your_token>"
```

## Configuration

Update the `src/.env` file with your environment-specific settings:

```plaintext
SECRET_KEY=your-secret-key
DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=your-database-host
DB_PORT=your-database-port
EMAIL_HOST=your-email-host
EMAIL_PORT=your-email-port
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email-user
EMAIL_HOST_PASSWORD=your-email-password
VENON_BOT_ENDPOINT=your-venon-bot-endpoint
ALLOWED_HOSTS=your-allowed-hosts (comma-separated)
CORS_ALLOWED_ORIGINS=your-cors-allowed-origins (comma-separated)
REDIS_CONN=redis://redis:6379/0
```

## Testing

Run tests with:
```bash
cd src
python manage.py test
```

## Code Quality

Format and lint the code:
```bash
# Format with black
black src/

# Sort imports
isort src/

# Lint with flake8
flake8 src/

# Type check with mypy
mypy src/
```

## Roadmap

- Add pre-commit hooks for sanitizing and testing
- Increase testing coverage
- Add multitenancy support
- Add Swagger/OpenAPI documentation
- Add invoice integration

## Acknowledgments

- [Django](https://www.djangoproject.com/) - Web framework used
- [Venon Bot](https://github.com/orkestral/venom) - WhatsApp bot library

## License

This project is licensed under the [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/) License.

You are free to:
- Share: Copy and redistribute the material in any medium or format.
- Adapt: Remix, transform, and build upon the material.

Under the following terms:
- **Attribution**: You must give appropriate credit, provide a link to the license, and indicate if changes were made.
- **NonCommercial**: You may not use the material for commercial purposes.

For more information, refer to the [LICENSE](LICENSE) file.