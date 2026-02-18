# Hottle Restaurant - SMS Ordering Agent

An AI-powered restaurant ordering agent built with OpenAI function calling, FastAPI, and React. Customers can chat with the agent to browse the menu, place pickup/delivery orders, and get order confirmations in real time.

## Tech Stack

**Backend:** Python, FastAPI, OpenAI API, Google Maps API
**Frontend:** React 19, Vite, JavaScript (JSX)

## Project Structure

```
sms-agent/
├── server.py                  # FastAPI backend server
├── main.py                    # CLI-based chat agent
├── food_menu.py               # Restaurant info & menu data
├── calculator_tool.py         # Order total calculation
├── time_tool.py               # Schedule time normalization
├── delivery_tool.py           # Delivery address validation
├── delivery_distance_checker.py
├── distance_matrix.py         # Google Maps distance matrix
├── address_geocoder.py        # Address geocoding
├── google_maps_link.py        # Google Maps link generator
├── pickup_time_checker.py     # Pickup time validation
├── orders.json                # Stored orders (auto-generated)
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore
└── frontend/
    ├── index.html
    ├── vite.config.js
    ├── package.json
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        └── components/
            ├── Header.jsx
            ├── ChatWindow.jsx
            ├── ChatInput.jsx
            ├── MessageBubble.jsx
            └── OrderSummary.jsx
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- OpenAI API key
- Google Maps API key (with Distance Matrix & Geocoding enabled)

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd sms-agent
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in your actual keys:

| Variable              | Description                          |
|-----------------------|--------------------------------------|
| `OPENAI_API_KEY`      | Your OpenAI API key                  |
| `GOOGLE_MAP_API`      | Your Google Maps API key             |
| `DELIVERY_THRESHOLD`  | Max delivery distance in km          |
| `RESTAURANT_ADDRESS`  | Restaurant's physical address        |
| `COUNTRY`             | Country for address geocoding        |

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

### 5. Start the backend server

```bash
python server.py
```

The API server runs at `http://localhost:8000`.

### 6. Start the frontend dev server

```bash
cd frontend
npm run dev
```

The frontend runs at `http://localhost:5173` and proxies `/api` requests to the backend.

### 7. Open in browser

Visit `http://localhost:5173` to start chatting with the ordering agent.

## Running the CLI Agent (optional)

To use the agent in your terminal without the web UI:

```bash
python main.py
```

## API Endpoints

| Method | Endpoint      | Description              |
|--------|---------------|--------------------------|
| POST   | `/api/start`  | Start a new chat session |
| POST   | `/api/chat`   | Send a message           |
| GET    | `/api/orders` | List all confirmed orders|
