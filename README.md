# 🏛️ AuctionHouse - Premium Online Auction Platform

A feature-rich, real-time auction platform built with **Django**. It features a modern "Glassmorphism" UI, anti-sniping protection, and a secure mock payment gateway.

## ✨ Key Features

* **Real-Time Bidding Engine**: 
    * Live countdown timers.
    * **Anti-Sniping Logic**: Automatically extends auction time by 5 minutes if a bid is placed in the final moments.
    * Strict validation (cannot bid lower than current price).
* **Professional UI/UX**:
    * Responsive Glassmorphism design.
    * Premium gradients and animations.
    * Interactive Dashboard.
* **Auction Lifecycle**:
    * Create Listings with Image Uploads.
    * Search & Categorization (Electronics, Fashion, Vehicles, etc.).
    * Auto-closing of expired auctions.
* **Payment & Security**:
    * Secure Authentication (Login/Register).
    * Mock Payment Gateway with "Pay Now" functionality.
    * Notifications for outbid alerts and payment receipts.

## 🛠️ Tech Stack

* **Backend**: Python, Django 5
* **Frontend**: HTML5, CSS3 (Custom Glassmorphism), JavaScript
* **Database**: SQLite (Default) / PostgreSQL (Compatible)
* **Media**: Pillow (Image processing)

## 🚀 Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/auctionhouse.git](https://github.com/yourusername/auctionhouse.git)
    cd auctionhouse
    ```

2.  **Create a Virtual Environment:**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Apply Database Migrations:**
    ```bash
    python manage.py migrate
    ```

5.  **Create an Admin User:**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the Server:**
    ```bash
    python manage.py runserver
    ```
    Access the app at: `http://127.0.0.1:8000/`

## 📸 Screenshots

### 🏠 Home Page
![Home Page](screenshots/home.png)

### 🔐 Secure Login
![Login Page](screenshots/login.png)

### 📊 User Dashboard
![Dashboard](screenshots/dashboard.png)

### 💳 Secure Checkout
![Payment Page](screenshots/checkout.png)    

## 🧪 Testing

To run the automated unit tests for the bidding logic:
```bash
python manage.py test