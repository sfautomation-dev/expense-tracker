# Expense Categorizer Frontend

A modern React + Vite frontend for the Expense Categorizer application. Built with TailwindCSS, React Router, and React Query.

## Features

- Dashboard with expense overview and charts
- CSV file upload with drag-and-drop
- Transaction browsing with filtering and pagination
- Transaction detail view and category override
- Review page for transactions needing categorization
- Real-time backend connectivity indicator
- Responsive design for desktop and mobile

## Quick Start

### Local Development

```bash
npm install
npm run dev
```

The app will open at http://localhost:3000 and connect to http://localhost:8000 for the backend API.

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
VITE_API_URL=http://localhost:8000
```

### Build for Production

```bash
npm run build
npm run preview
```

## Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint
- `npm run format` - Format code with Prettier
- `npm run test` - Run tests with Vitest

## Project Structure

```
frontend/
├── src/
│   ├── api/              # API client and endpoints
│   ├── components/       # Reusable UI components
│   │   ├── ui/          # Basic UI components (Button, Input, etc.)
│   │   └── layout/      # Layout components (Header, PageContainer)
│   ├── features/        # Feature-specific components
│   │   ├── uploads/     # Upload feature
│   │   ├── transactions/ # Transaction management
│   │   └── review/      # Review feature
│   ├── hooks/           # Custom React hooks
│   ├── pages/           # Page components
│   ├── services/        # Application services
│   ├── utils/           # Utility functions
│   ├── constants/       # Constants and enums
│   ├── types/           # Type definitions (JS-style)
│   ├── router/          # React Router configuration
│   ├── App.jsx          # Main App component
│   ├── main.jsx         # Entry point
│   └── index.css        # Global styles
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.cjs
├── postcss.config.cjs
└── Dockerfile           # Production container
```

## Architecture

### State Management
- **React Query** (@tanstack/react-query) for server state
- Local React hooks for UI state

### Forms & Validation
- **react-hook-form** for form handling
- **zod** for schema validation

### API Communication
- **axios** for HTTP requests
- Automatic polling for upload job status

### Styling
- **TailwindCSS** for utility-first CSS
- **react-icons** and **@heroicons/react** for icons

### Routing
- **React Router v6** for client-side routing

### Notifications
- **react-hot-toast** for toast notifications

## Docker Support

Build the production image:

```bash
docker build -t expense-categorizer-frontend .
```

The image serves the built static files with Nginx and proxies API requests to the backend.

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Development Tips

### Adding a New Page

1. Create a new component in `src/pages/`
2. Add a route in `src/router/index.jsx`
3. Add navigation link in `src/components/layout/Header.jsx`

### Adding a New Component

1. Create in appropriate folder (`src/components/ui/`, `src/features/`, etc.)
2. Import and use in pages or other components
3. Add styles using TailwindCSS classes

### API Integration

1. Define endpoint function in `src/api/`
2. Create custom hook in `src/hooks/` if needed
3. Use hook in component and handle loading/error states

## Testing

Run tests with:

```bash
npm run test
```

Tests are located next to components with `.test.jsx` extension.

## Accessibility

- Semantic HTML elements
- ARIA labels and roles
- Keyboard navigation support
- Focus management in modals
- Color contrast compliance

## Performance

- Code splitting with React Router
- React Query caching and reuse
- Image optimization (using icon libraries instead of files)
- Lazy loading of components

## Notes

Optional asset path for future use: `/mnt/data/A_flat-style_digital_illustration_represents_a_sof.png`

This path can be referenced in components as needed for hero images or illustrations without requiring the file to exist locally.
