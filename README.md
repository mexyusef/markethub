# MarketHub

MarketHub is built with Django for the backend and Vue.js for the frontend, and it's designed to be scalable and modern. Think of it as a solid foundation for any online store with all the features you'd expect.

## What's Under the Hood

### Backend
- Django 5.1+ with Django REST Framework for the APIs
- PostgreSQL 15+ for the database
- Redis 7+ for caching and as a message broker for Celery
- Celery 5.x for handling background tasks (like sending emails, processing images, etc.)
- Various AWS services for storage and content delivery

### Frontend
- Vue.js 3 with the Composition API (pretty nice once you get used to it)
- Vuetify 3 for the UI components (makes things look decent without too much effort)
- Pinia for state management
- Vite as the build tool (fast as lightning)

### DevOps & Other Stuff
- Docker & Docker Compose for containerization
- GitHub Actions for CI/CD
- Poetry for Python dependency management
- Sentry for monitoring and error tracking

## What Can It Do?

Here's a rundown of the features:

- Product catalog with image processing
- Sign in with Google and GitHub (no need to create yet another account)
- Shopping cart and wishlist for customers
- Payment processing with Stripe and PayPal
- Admin dashboard where you can manage products, orders, and users
- Automatic image optimization and CDN delivery
- Works well on mobile and desktop
- Search and filtering to help customers find what they need
- Email notifications for order updates and more
- Analytics to keep track of how the store is doing

## Getting Started

To run this thing locally, you'll need:

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose

### Setting It Up for Development

1. **First things first - clone the repo**
   ```bash
   git clone https://github.com/mexyusef/markethub
   cd markethub
   ```

2. **Set up the backend**
   ```bash
   cd backend
   poetry install  # install Python dependencies
   poetry shell    # activate the virtual environment
   python manage.py migrate  # set up the database
   python manage.py createsuperuser  # create an admin account
   python manage.py runserver  # start the Django server
   ```

3. **Set up the frontend**
   ```bash
   cd frontend
   bun install  # install JavaScript dependencies
   bun dev      # start the Vue.js development server
   ```

4. **Or use Docker if you prefer containers (recommended)**
   ```bash
   docker-compose up -d  # starts everything in the background
   ```

## How It's Organized

The project structure looks like this:

```
markethub/
├── backend/                 # Django backend code
│   ├── apps/               # Different Django apps (products, users, etc.)
│   ├── config/             # Django settings and configuration
│   ├── requirements/       # Python dependencies
│   └── manage.py
├── frontend/               # Vue.js frontend code
│   ├── src/                # Source code for the frontend
│   ├── public/             # Static assets
│   └── package.json
├── docker-compose.yml      # Docker configuration for local dev
├── .github/workflows/      # CI/CD pipelines
└── docs/                   # Documentation
```

## Documentation

Once everything's running, you can check out:

- API Documentation: http://localhost:8000/api/docs/
- Admin Interface: http://localhost:8000/admin/
- Frontend: http://localhost:3000/

## Contributing

If you want to contribute to MarketHub, here's how to get started:

1. Fork the repository
2. Create a feature branch for your changes
3. Make your code changes
4. Add tests if you can (they help catch bugs)
5. Submit a pull request with a description of what you did

## License

This project is licensed under the MIT License - feel free to use it however you want, just keep the copyright notice.