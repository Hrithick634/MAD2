# Vehicle Parking App V2

A comprehensive multi-user parking management system with Vue.js frontend and Flask REST API backend.

## Features

### Admin Features
- Full CRUD operations for parking lots
- Dynamic parking spot creation
- View occupancy statistics
- Manage users
- Delete lots (only when all spots are vacant)

### User Features
- User registration and login
- View available parking lots
- Book parking spots (auto-assign first available)
- Release parking spots
- View reservation history
- Export parking history to CSV (async background job)

### Technical Features
- JWT-based authentication with role-based access control
- Redis caching for improved performance (5-minute expiry)
- Celery background jobs for CSV exports
- SQLite database with SQLAlchemy ORM
- RESTful API design

## Tech Stack

- **Backend**: Flask, SQLAlchemy, Redis, Celery, Flask-JWT-Extended
- **Frontend**: Vue.js 3, Bootstrap 5, Axios, Vue Router
- **Database**: SQLite
- **Cache/Queue**: Redis

## Project Structure

```
vehicle_parking_app/
├── backend/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user_model.py
│   │   ├── parking_lot_model.py
│   │   ├── parking_spot_model.py
│   │   └── reservation_model.py
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── admin_routes.py
│   │   ├── user_routes.py
│   │   └── job_routes.py
│   ├── exports/
│   ├── app.py
│   ├── config.py
│   ├── cache.py
│   ├── utils.py
│   ├── init_db.py
│   └── celery_worker.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.vue
│   │   │   ├── Register.vue
│   │   │   ├── AdminDashboard.vue
│   │   │   ├── UserDashboard.vue
│   │   │   ├── ParkingLotList.vue
│   │   │   ├── ParkingLotForm.vue
│   │   │   ├── ParkingSummary.vue
│   │   │   └── ExportCSV.vue
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── router.js
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 20+
- Redis server

### Backend Setup

1. **Install Python dependencies** (already configured in this Replit):
   ```bash
   # Dependencies are auto-managed by Replit
   ```

2. **Initialize the database**:
   ```bash
   cd backend
   python init_db.py
   ```
   This creates the SQLite database and a default admin user:
   - Username: `admin`
   - Password: `admin123`

3. **Start Redis** (if not running):
   ```bash
   redis-server &
   ```

4. **Run the Flask API**:
   ```bash
   cd backend
   python app.py
   ```
   The API will be available at `http://localhost:5000/api`

5. **Start Celery worker** (optional, for background jobs):
   ```bash
   cd backend
   celery -A celery_worker.celery_app worker --loglevel=info
   ```

### Frontend Setup

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Run the development server**:
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:5000`

## API Endpoints

### Authentication (`/api/auth`)
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login

### Admin (`/api/admin`) - Requires admin role
- `GET /api/admin/parking-lots` - Get all parking lots
- `POST /api/admin/parking-lots` - Create parking lot
- `PUT /api/admin/parking-lots/<id>` - Update parking lot
- `DELETE /api/admin/parking-lots/<id>` - Delete parking lot
- `GET /api/admin/users` - Get all users
- `GET /api/admin/stats` - Get system statistics
- `GET /api/admin/parking-spots` - Get all parking spots

### User (`/api/user`) - Requires authentication
- `GET /api/user/parking-lots` - Get available parking lots
- `POST /api/user/book-spot` - Book a parking spot
- `PUT /api/user/release-spot/<id>` - Release a parking spot
- `GET /api/user/reservations` - Get user's reservation history
- `GET /api/user/active-reservation` - Get active reservation

### Jobs (`/api/job`) - Requires authentication
- `POST /api/job/export-csv` - Trigger CSV export (async)
- `GET /api/job/export-status/<task_id>` - Check export status

## Database Schema

### User
- `id` (Integer, Primary Key)
- `username` (String, Unique)
- `password_hash` (String)
- `email` (String, Unique)
- `role` (String: 'admin' or 'user')

### ParkingLot
- `id` (Integer, Primary Key)
- `prime_location_name` (String)
- `price` (Float, per hour)
- `address` (String)
- `pin_code` (String)
- `number_of_spots` (Integer)

### ParkingSpot
- `id` (Integer, Primary Key)
- `lot_id` (Integer, Foreign Key)
- `status` (String: 'A' for Available, 'O' for Occupied)

### Reservation
- `id` (Integer, Primary Key)
- `user_id` (Integer, Foreign Key)
- `spot_id` (Integer, Foreign Key)
- `parking_timestamp` (DateTime)
- `leaving_timestamp` (DateTime, nullable)
- `parking_cost` (Float, nullable)

## Usage Guide

### As Admin
1. Login with default credentials (`admin` / `admin123`)
2. Create parking lots with location details and number of spots
3. View dashboard statistics
4. Manage parking lots (edit/delete)
5. View all users and reservations

### As User
1. Register a new account
2. Login with your credentials
3. Browse available parking lots
4. Book a parking spot
5. Release the spot when done (cost calculated automatically)
6. View reservation history
7. Export history to CSV

## Caching Strategy

Redis caching is implemented for:
- Parking lot listings
- Parking spot availability

Cache expires after 5 minutes and is automatically invalidated on updates.

## Background Jobs

### CSV Export (User-triggered)
- Asynchronous export of user's reservation history
- Files saved to `backend/exports/`
- Status can be checked via API

### Daily Reminder (Scheduled)
- Sends reminders to users with active reservations
- Prints to console (can be configured for email)

### Monthly Report (Scheduled)
- Generates HTML summary of monthly activity
- Prints to console (can be configured for email)

## Development Notes

- All API responses are in JSON format
- CORS is enabled for frontend-backend communication
- JWT tokens expire after 24 hours
- Password hashing uses Werkzeug security
- Database connections are properly managed with session cleanup

## License

This project is for educational purposes.
