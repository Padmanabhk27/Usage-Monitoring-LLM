# Enterprise Usage Monitoring & Admin Platform

**GitHub Repository:** [https://github.com/Padmanabhk27/Usage-Monitoring-LLM.git](https://github.com/Padmanabhk27/Usage-Monitoring-LLM.git)

## 1. Overall System Design

The platform is designed as a modern web application enabling users to interact with the Groq Large Language Model (LLM) while providing strict Token usage monitoring and administrative control.

**Architecture:** Client-Server
-   **Frontend:** A Single Page Application (SPA) built with **React (Vite)**. It utilizes **TailwindCSS** for responsive styling and **Chart.js** for visualizing usage data. It communicates with the backend via a REST API.
-   **Backend:** A high-performance web API built with **Python FastAPI**. It serves as the bridge between the frontend, the database, and the external Groq API. It handles authentication, request proxying, cost calculation, and logging.
-   **Database:** **SQLite** is used for persistent storage of user credentials, profiles, and immutable interaction logs.

## 2. API Structure

The backend API is compartmentalized into three primary functionality groups:

### Authentication (`/api/auth`)
-   `POST /api/auth/register`: Registers a new user with email and password.
-   `POST /api/auth/token`: Authenticates a user and returns a JWT access token for session management.

### Chat Interface (`/api/chat`)
-   `POST /api/chat/send`: The core interaction endpoint. It accepts a user query, forwards it to the Groq API, calculates the Token cost of the request and response, and logs the transaction to the database before returning the LLM's response.

### Admin Dashboard (`/api/admin`)
-   `GET /api/admin/stats`: Retrieves aggregated platform statistics, including total tokens consumed and total estimated cost.
-   `GET /api/admin/users-usage`: Returns a detailed breakdown of token usage and costs per user.
-   `GET /api/admin/users`: Retrieves a list of all registered users.
-   `POST /api/admin/users`: Creates a new user with specific roles (Admin/User).
-   `PUT /api/admin/users/{user_id}`: Updates an existing user's details (email, role, status).
-   `DELETE /api/admin/users/{user_id}`: Deletes a user account.

## 3. Data Modeling Approach

The application uses **SQLAlchemy** ORM to map Python classes to database tables. The schema is designed for relational integrity and efficient querying of usage stats.

### User Model (`users` table)
-   `id`: Primary Key.
-   `email`: Unique identifier for login.
-   `hashed_password`: Securely stored password hash.
-   `role`: Defines access level (`user` or `admin`).
-   `is_active`: Boolean flag to enable/disable access.
-   `interactions`: Relationship linking a user to their chat history.

### Interaction Model (`interactions` table)
-   `id`: Primary Key.
-   `user_id`: Foreign Key linking to the `User` model.
-   `query`: The text prompt sent by the user.
-   `response`: The text completion text received from the LLM.
-   `prompt_tokens`: Count of tokens in the input.
-   `completion_tokens`: Count of tokens in the output.
-   `total_tokens`: Sum of prompt and completion tokens.
-   `cost`: Financial cost calculated based on token counts.
-   `timestamp`: Date and time of the interaction.

## 4. Assumptions Made

-   **Pricing Model**: The application calculates cost based on a fixed rate assumption for the Llama3-70b model (approx. $0.59 per 1M input tokens and $0.79 per 1M output tokens). This is a placeholder and can be updated for different models.
-   **Single Admin Origin**: It is assumed that the first user or a specifically seeded user acts as the Super Admin. Subsequent admins are promoted by granular updates.
-   **Currency**: All costs are calculated and displayed in USD ($).
-   **Environment**: SQLite is assumed sufficient for the current scale usage. For high-volume production, this would be migrated to PostgreSQL or MySQL.

## 5. How Dummy Data is Used

**No pre-generated dummy data is used for the core functionality.** 
The application relies entirely on **live interaction data**. When a user types a message and sends it to the LLM, the real token counts and real responses are captured and stored in the database. The Admin dashboard visualizations reflect this actual usage history, ensuring the monitoring is authentic to the user's activity.

## 6. Future Improvements

-   **Real-time WebSocket Updates**: Implementing WebSockets to push usage updates to the admin dashboard instantly without requiring a page refresh.
-   **Granular RBAC**: Expanding the permission system to allow for custom roles beyond just 'Admin' and 'User' (e.g., 'Auditor', 'Finance Manager').
-   **Date Range Filtering**: Adding global date pickers to the dashboard to filter usage reports by specific timeframes (e.g., "Last 30 Days", "Custom Range").
-   **Export Functionality**: Enabling admins to export usage reports to CSV or PDF formats.
