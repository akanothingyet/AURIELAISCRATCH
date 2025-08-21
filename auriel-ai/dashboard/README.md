# Dashboard - Next.js Frontend with shadcn/ui

Elite client interface for AurielAI video processing platform. Built with Next.js 14, TypeScript, and shadcn/ui components.

## Features

- **Video Upload & Management**: Drag-and-drop video upload with progress tracking
- **Real-time Processing**: WebSocket integration for live processing updates
- **Client Management**: Elite client profiles and project organization
- **Analytics Dashboard**: Performance metrics and AI insights
- **Quality Control**: Manual review and approval workflows
- **Export Management**: Multi-platform delivery and optimization

## Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **UI Library**: shadcn/ui components
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Data Fetching**: React Query
- **Real-time**: WebSocket integration
- **Authentication**: NextAuth.js

## Structure

```
dashboard/
├── app/                    # Next.js 14 App Router
│   ├── (auth)/            # Authentication pages
│   ├── (dashboard)/       # Main dashboard pages
│   ├── api/               # API routes
│   ├── globals.css        # Global styles
│   ├── layout.tsx         # Root layout
│   └── page.tsx           # Home page
├── components/            # React components
│   ├── ui/                # shadcn/ui components
│   ├── dashboard/         # Dashboard-specific components
│   ├── video/             # Video-related components
│   └── forms/             # Form components
├── lib/                   # Utilities and configurations
├── hooks/                 # Custom React hooks
├── types/                 # TypeScript type definitions
├── stores/                # Zustand stores
└── public/                # Static assets
```

## Getting Started

```bash
cd dashboard
npm install
npm run dev
```

Access the dashboard at: https://localhost:3000

## Environment Variables

See `.env.example` for required environment variables.

## Key Pages

- **Dashboard**: Overview and metrics
- **Upload**: Video upload and processing
- **Projects**: Client project management
- **Analytics**: Performance insights
- **Quality Control**: Review and approval
- **Settings**: Configuration and preferences