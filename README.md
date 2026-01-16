# Hotel-Room-Booking-System
The Hotel Booking System is a web application that allows users to search and book hotel rooms online. It provides real-time room availability, secure login, booking confirmation, and an admin panel to manage rooms, users, and reservations.

Tech Stack:

Frontend: HTML, CSS, JavaScript

Backend: Python (Flask)

Database: SQLite

Templating: Jinja Templates

Authentication: Flask Session

Functionalities (Clear Breakdown)

👤 User Features
Feature	Description
Register/Login	User account creation and authentication
Room Browsing	View available rooms with price, type, images
Room Booking	Select check-in & check-out dates and confirm booking
Booking History	View & manage booked rooms
Logout	Secure session logout

🗂️ Admin Features
Feature	Description
Add/Update/Delete Rooms	Manage room categories & prices
View Bookings	Track bookings in real-time
Manage Users	View registered users
Approve/Cancel Bookings	Control reservations
🗄️ Database & Storage

SQLite database stores:

Table Name	Stores
users	User details
rooms	Room info, price, type
booking	Booking details, dates
admin	Admin login credentials
