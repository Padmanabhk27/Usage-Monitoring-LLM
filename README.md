# Enterprise Usage Monitoring & Admin Platform

This project is a usage monitoring and administration platform that enables users to interact with a Groq LLM while tracking token usage and associated costs. It features a modern React frontend and a robust FastAPI backend.

## Table of Contents
- [System Design](#system-design)
- [API Structure](#api-structure)
- [Data Modeling](#data-modeling)
- [Setup & Installation](#setup--installation)
- [Assumptions](#assumptions)
- [Future Improvements](#future-improvements)

## System Design

The system follows a standard Client-Server architecture:

-   **Frontend**: Built with **React** (Vite), using **TailwindCSS** for styling and **Chart.js** for visualization. It provides two main views:
    -   **User Chat**: A clean interface for interacting with the LLM.
    -   **Admin Dashboard**: A restricted area displaying aggregated usage statistics, cost estimations, and user activity tables.
-   **Backend**: Built with **FastAPI** (Python). It handles authentication, proxying requests to Groq, logging interactions to the database, and serving aggregated stats.
-   **Database**: **SQLite** is used for simplicity and portability. It stores user profiles and interaction logs.

## API Structure

The API is organized into three main routers:

-   **Auth** (`/api/auth`)
    -   `POST /register`: Create a new user account.
    -   `POST /token`: Login to receive a JWT access token.
-   **Chat** (`/api/chat`)
    -   `POST /send`: Send a message to the LLM. This endpoint calls the Groq API, calculates token usage/cost, and saves the interaction to the DB.
-   **Admin** (`/api/admin`)
    -   `GET /stats`: Global usage statistics (Total tokens, Total cost).
    -   `GET /users-usage`: Per-user breakdown of usage.

## Data Modeling

We use SQLAlchemy with the following schema:

1.  **User**:
    -   `id`, `email`, `hashed_password`, `role` (admin/user), `is_active`
2.  **Interaction**:
    -   `id`, `user_id` (FK), `query`, `response`
    -   `prompt_tokens`, `completion_tokens`, `total_tokens`
    -   `cost`, `timestamp`

## Setup & Installation

### Prerequisites
-   Python 3.8+
-   Node.js 16+ (Required for frontend)
-   Groq API Key

### Backend Setup
1.  Navigate to the `backend` directory.
2.  Create a `.env` file and add your Groq API key:
    ```
    GROQ_API_KEY=your_api_key_here
    ```
3.  Create a virtual environment and install dependencies:
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    
    pip install -r requirements.txt
    ```
4.  Run the server:
    ```bash
    # Run from the root directory (c:/Users/Admin/Desktop/B2)
    python -m uvicorn backend.main:app --reload
    ```
    The API will be available at `http://localhost:8000`. API Docs at `http://localhost:8000/docs`.

### Frontend Setup
1.  Navigate to the `frontend` directory.
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Run the development server:
    ```bash
    npm run dev
    ```
4.  Open `http://localhost:5173` in your browser.

## Assumptions
-   **Pricing**: Costs are estimated based on hardcoded rates for Llama3-70b (approx. $0.59/$0.79 per 1M tokens) as a placeholder.
-   **Authentication**: Simple JWT auth. The first user registered is not automatically admin; you may need to manually update the role in the DB or use a seed script for a true admin.
-   **Environment**: SQLite is sufficient for this demonstration.

## Future Improvements
-   **Real-time updates**: Use WebSockets for live usage tracking.
-   **More Granular Roles**: Elaborate RBAC.
-   **Date Filtering**: Allow admins to filter usage by date range.
-   **Stream Responses**: Support streaming for the chat interface.

