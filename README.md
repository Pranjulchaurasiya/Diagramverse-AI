# DiagramVerse AI

**Research-grade diagrams in seconds.**

Generate workflow, architecture, UML, and multipurpose academic/research diagrams from a single prompt using Amazon Bedrock Nova Pro.

## Features

- 🎨 Generate diagrams from natural language prompts
- 🔄 Live editing: modify labels, nodes, and orientation
- 📥 Export to PNG, SVG, PDF, and JSON
- 💳 Credit-based system with promo codes
- 💰 Payment integration (Razorpay & Stripe)
- 🌓 Light/Dark theme toggle
- 👨‍💼 Admin dashboard for user & system management
- 📱 Fully responsive design

## Tech Stack

- **Frontend**: HTML, CSS, JavaScript (Mermaid.js for rendering)
- **Backend**: Python FastAPI
- **AI Model**: Amazon Bedrock Nova Pro
- **Database**: SQLite
- **Payments**: Razorpay & Stripe

## Setup

### 1. Clone and Install

```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env
# Edit .env with your credentials
```

### 2. Configure Environment

Edit `.env` file with your:
- AWS Bedrock credentials
- Admin login credentials
- Payment gateway keys (Razorpay/Stripe)
- JWT secret

### 3. Run the Application

```bash
# Start FastAPI backend
cd backend
python main.py
```

Visit `http://localhost:8000` in your browser.

## Default Credits

New users receive **5 free credits** upon registration.

## Credit Packs

- 20 credits
- 75 credits
- 200 credits
- Unlimited monthly pass

## Admin Access

Admin dashboard is accessible only with server-side credentials defined in `.env`.

## Security

- All sensitive credentials use environment variables
- Never commit `.env` to version control
- JWT-based authentication
- Password hashing with bcrypt

## License

Proprietary - DiagramVerse AI
