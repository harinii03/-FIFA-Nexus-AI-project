# 🏆 FIFA Nexus AI — Stadium Operating System (World Cup 2026)

> Tagline: "One AI Platform. One Stadium. Zero Chaos."  
> Mission: A futuristic Stadium Operating System designed for the FIFA World Cup 2026, combining Generative AI, real-time telemetry, and 3D interactive Digital Twins.

---

## 🚀 Quick Start: Run the Interactive 3D Demo

To launch the high-fidelity 3D command center immediately:
1. Open a terminal or PowerShell in this project directory.
2. Run the built-in Python web server:
   ```powershell
   python -m http.server 8000
   ```
3. Open your web browser and go to:
   ```
   http://localhost:8000
   ```

You will see:
- A cinematic landing page featuring an interactive rotating holographic globe.
- An **"Enter Command Center"** gateway leading to the FIFA Nexus OS dashboard.
- A fully rotatable 3D Digital Twin Stadium with interactive hotspots (Gates, Medical, Parking, Sectors).
- A role switcher to cycle through **Organizer, Security, Medical, Transit, Staff, Volunteer, and Fan** dashboards.
- An interactive **AI Copilot** that uses local heuristics to simulate Gemini API responses (suggesting re-routing, dispatching, and queue management).
- A real-time telemetry simulation feeding mock WebSockets data into live charts (Chart.js) and sensor meters.

---

## 🛠️ Codebase Architecture

This repository contains the complete blueprint for a production deployment, structured as follows:

```
world cup 2026/
├── index.html                   # Main entry point for the high-fidelity runable demo
├── README.md                    # This documentation file
├── frontend/                    # Next.js Production-Ready Frontend
│   ├── package.json             # React, Three.js, GSAP, Tailwind CSS dependencies
│   ├── tsconfig.json            # TypeScript compile configurations
│   ├── tailwind.config.js       # Custom neon colors and glassmorphic designs
│   └── src/
│       ├── app/
│       │   ├── globals.css      # Core style definitions (scanlines, custom scrollbars)
│       │   ├── layout.tsx       # Standard Next.js entry HTML layout
│       │   └── page.tsx         # Responsive React command center layout
│       ├── components/
│       │   ├── DigitalTwin.tsx  # React Three Fiber 3D Stadium mesh and controls
│       │   ├── AICopilot.tsx    # Generative AI Copilot sidebar widget
│       │   └── RoleDashboard.tsx# Core component managing custom role UIs
│       └── context/
│           └── AppContext.tsx   # Global state provider for WebSockets and mock telemetry
└── backend/                     # FastAPI Production-Ready Backend
    ├── requirements.txt         # FastAPI, SQLAlchemy, websockets, google-generativeai
    ├── main.py                  # API routes, CORSMiddleware, WebSockets broadcaster
    ├── database.py              # PostgreSQL database session pools
    ├── models.py                # Database entity mappings (Users, Telemetry, Incidents)
    ├── schemas.py               # Pydantic serialization verification models
    └── routers/
        ├── auth.py              # Role-based OAuth2 JWT authentication
        ├── telemetry.py         # Submitting and polling live metrics
        └── ai.py                # Google Gemini API integration (models prompt builder)
```

---

## 🗄️ Database Schema Design (PostgreSQL)

The system is designed around a relational database containing:
- **`users`**: Storing accounts with a role enumerator (`fan`, `volunteer`, `venue_staff`, `security`, `medical`, `transportation`, `organizer`).
- **`stadium_telemetry`**: Storing historical time-series entries of crowd load, parking loads, and gate wait averages.
- **`incidents`**: Storing reports, their severity levels (`low`, `medium`, `high`, `critical`), status (`reported`, `dispatched`, `resolved`), and the assigned responder.

Refer to [models.py](file:///c:/Users/nithin.k/Downloads/world%20cup%202026/backend/models.py) for the SQLAlchemy definitions.

---

## 🤖 Generative AI: Gemini API Integration

The backend leverages the Google Gemini API to analyze current stadium states.
Refer to [ai.py](file:///c:/Users/nithin.k/Downloads/world%20cup%202026/backend/routers/ai.py) to inspect the prompt building structure.
When a user queries the copilot, the system automatically pulls the latest telemetry readings and active incidents list, embeds them as a structured string, and sends a prompt to `gemini-1.5-flash`:

```python
system_role_instruction = (
    "You are the FIFA World Cup 2026 Stadium Operating System AI (FIFA Nexus OS). "
    "You are currently assisting a user with the role of '{current_user.role.value}'. "
    "Generate professional, actionable operational suggestions. Keep the response to 3-5 sentences."
)
```

---

## 🏗️ Production Deployment Guide

### Prerequisites
- Node.js >= 18.0
- Python >= 3.10
- PostgreSQL Database instance

### Step 1: Deploy Backend (FastAPI)
1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Set environment variables:
   ```bash
   export DATABASE_URL="postgresql://user:password@host:5432/db"
   export GEMINI_API_KEY="your-google-gemini-key"
   ```
4. Run the API server using Uvicorn:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

### Step 2: Deploy Frontend (Next.js)
1. Navigate to the `frontend/` directory:
   ```bash
   cd ../frontend
   ```
2. Install Node packages:
   ```bash
   npm install
   ```
3. Run the Next.js dev server:
   ```bash
   npm run dev
   ```
4. Open the production frontend at `http://localhost:3000`.

---

## 🏆 Development Standards met
- **Premium Apple-Inspired Aesthetics**: Glassmorphic panels, glowing neon markers, Outfit typography.
- **Micro-Interactions**: Smooth GSAP transitions that fly camera perspective inside the 3D twin canvas.
- **Zero Placeholders**: Includes a fully interactive, runable demo using pure WebGL geometries and Chart.js dashboards.
- **Robust Schema**: Role-based endpoints protected by standard JWT validation.
