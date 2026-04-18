# LLM Orchestration Layer - Frontend

A modern, production-grade Next.js frontend for the LLM Orchestration Layer.

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: TailwindCSS
- **UI Components**: shadcn/ui (Radix UI primitives)
- **Icons**: Lucide React
- **HTTP Client**: Axios
- **Charts**: Recharts

## Features

- 🎨 Modern, responsive UI with dark mode support
- 🚀 Real-time LLM generation interface
- 📊 Statistics and monitoring dashboard
- 💰 Cost tracking and budget management
- 🧠 Model management and configuration
- 🏥 Health status monitoring
- 🔄 Response fusion and caching controls
- 📱 Mobile-responsive design

## Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000` (or configured via `NEXT_PUBLIC_API_URL`)

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Configure environment variables:
```bash
cp .env.local.example .env.local
```

Edit `.env.local` and set your API URL:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development

Run the development server:
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Production Build

Build the application:
```bash
npm run build
```

Start the production server:
```bash
npm start
```

## Docker Deployment

Build the Docker image:
```bash
docker build -t llm-orch-frontend .
```

Run with Docker:
```bash
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://orchestrator:8000 llm-orch-frontend
```

Or use the provided docker-compose file:
```bash
cd ../docker
docker-compose -f docker-compose-with-frontend.yml up
```

## Project Structure

```
frontend/
├── src/
│   ├── app/              # Next.js app directory
│   │   ├── globals.css   # Global styles
│   │   ├── layout.tsx    # Root layout
│   │   └── page.tsx      # Home page
│   ├── components/       # React components
│   │   ├── ui/          # shadcn/ui components
│   │   └── Dashboard.tsx # Main dashboard
│   └── lib/             # Utilities
│       ├── api.ts       # API client
│       └── utils.ts     # Helper functions
├── public/              # Static assets
├── Dockerfile          # Docker configuration
├── package.json        # Dependencies
├── tailwind.config.ts  # Tailwind configuration
└── tsconfig.json       # TypeScript configuration
```

## API Integration

The frontend communicates with the backend API using the endpoints:

- `POST /generate` - Generate LLM responses
- `GET /health` - Health check
- `GET /models` - List available models
- `GET /statistics` - Get statistics
- `GET /cost/status` - Get budget status
- `POST /cache/clear` - Clear cache

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | `http://localhost:8000` |
| `NODE_ENV` | Environment mode | `development` |

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

Same as the parent project.
