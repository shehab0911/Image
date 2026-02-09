# Next.js Frontend for Multimodal AI System

Modern, full-featured web interface for the Multimodal Generative AI System.

## Features

- ✨ **Text-to-Image** - Generate stunning images from descriptions
- 🎨 **Image-to-Image** - Transform images with AI
- 🎬 **Text-to-Video** - Create videos from text prompts
- 📝 **Image-to-Text** - Extract captions, OCR, and understanding
- 🎯 **Real-time Task Tracking** - Monitor generation progress
- 🌙 **Dark Mode** - Comfortable dark theme support
- 📱 **Responsive Design** - Works on mobile, tablet, and desktop
- ⚡ **Fast & Modern** - Built with Next.js 14 and TypeScript

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **HTTP Client**: Axios
- **UI Components**: React Icons, Custom components
- **Notifications**: React Hot Toast

## Prerequisites

- Node.js 18+
- npm or yarn
- Running backend API on http://localhost:8000

## Getting Started

### 1. Install Dependencies

```bash
npm install
```

Or with yarn:

```bash
yarn install
```

### 2. Configure Environment

Create `.env.local`:

```bash
cp .env.local.example .env.local
```

Edit `.env.local` if your API is on a different host/port:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                  # Next.js app directory
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Home page
│   ├── text-to-image/   # Text-to-Image page
│   ├── image-to-image/  # Image-to-Image page
│   ├── text-to-video/   # Text-to-Video page
│   └── image-to-text/   # Image-to-Text page
│
├── components/          # React components
│   ├── FileUpload.tsx   # File upload with preview
│   ├── StatusBadge.tsx  # Task status display
│   ├── Navbar.tsx       # Navigation bar
│   ├── Alert.tsx        # Alert/notification components
│   ├── Loading.tsx      # Loading states
│   └── index.ts         # Component exports
│
├── lib/                 # Utility functions
│   ├── api.ts          # API client functions
│   ├── store.ts        # Zustand store
│   └── constants.ts    # App constants
│
├── styles/             # Stylesheets
│   └── globals.css     # Global styles with Tailwind
│
├── public/             # Static assets
├── next.config.js      # Next.js configuration
├── tailwind.config.ts  # Tailwind configuration
├── tsconfig.json       # TypeScript configuration
└── package.json        # Dependencies
```

## Usage

### Text-to-Image Generation

1. Navigate to **Text-to-Image** tab
2. Enter a detailed prompt (e.g., "a sunset over mountains")
3. Adjust parameters:
   - Negative prompt (what to avoid)
   - Image dimensions (256, 384, 512, 640, 768)
   - Inference steps (10-150, more = better quality)
   - Guidance scale (1-20, higher = follow prompt closely)
   - Seed (optional, for reproducibility)
4. Click "Generate Image"
5. Wait for generation to complete
6. View result in the sidebar

### Image-to-Image Transformation

1. Navigate to **Image-to-Image** tab
2. Upload an image
3. Enter transformation prompt
4. Adjust parameters:
   - Strength (0-1, 0 = keep original, 1 = full transformation)
   - Other parameters same as text-to-image
5. Click "Transform Image"
6. Wait for result

### Text-to-Video Generation

1. Navigate to **Text-to-Video** tab
2. Enter description
3. Adjust parameters:
   - Number of frames (8-120)
   - FPS (frames per second)
   - Duration
4. Click "Generate Video"
5. ⏱️ Video generation takes 2-5 minutes
6. Monitor progress in sidebar

### Image-to-Text Analysis

1. Navigate to **Image-to-Text** tab
2. Upload image
3. Select analysis mode:
   - **Caption**: Generate descriptions
   - **OCR**: Extract text from image
   - **Understand**: Analyze image content
4. Click "Analyze"
5. View results

## API Integration

The frontend communicates with the backend API at `/api/v1/` endpoints:

### Available Endpoints

```
POST   /api/v1/text-to-image/generate
GET    /api/v1/text-to-image/{task_id}
POST   /api/v1/image-to-image/transform
GET    /api/v1/image-to-image/{task_id}
POST   /api/v1/text-to-video/generate
GET    /api/v1/text-to-video/{task_id}
POST   /api/v1/image-to-text/caption
POST   /api/v1/image-to-text/ocr
POST   /api/v1/image-to-text/understand
GET    /api/v1/image-to-text/{task_id}
GET    /api/v1/health
```

See [API Documentation](http://localhost:8000/docs) for details.

## Building for Production

### Build Static Export

```bash
npm run build
```

This creates an optimized production build in the `.next` directory.

### Run Production Build

```bash
npm run start
```

## Customization

### Change Styles

Edit `tailwind.config.ts` to customize colors, fonts, etc.

### Add New Pages

Create new directories in `app/` following Next.js conventions.

### Extend Components

Modify components in `components/` or create new ones.

### Update API Client

Edit `lib/api.ts` to add new API endpoints or modify request/response handling.

## Troubleshooting

### API Connection Error

**Problem**: "Cannot reach the API server"

**Solution**:
1. Ensure backend is running: `docker-compose up -d`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Verify firewall/network settings
4. Check backend logs: `docker-compose logs api`

### Images Not Loading

**Problem**: "Failed to load generated image"

**Solution**:
1. Check if file exists in backend output directory
2. Verify API response includes correct file path
3. Check CORS settings if API is on different domain

### Task Not Updating

**Problem**: "Task status not updating"

**Solution**:
1. Check polling interval in `lib/constants.ts`
2. Verify API is returning correct task status
3. Check browser console for errors

## Performance Tips

1. **Reduce inference steps** for faster generation
2. **Use GPU** on backend for faster processing
3. **Adjust guidance scale** for quality vs speed
4. **Cache results** for repeated tasks
5. **Use video.js** player for large video files

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend API URL |

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/)
- [Zustand Store](https://github.com/pmndrs/zustand)
- [React Icons](https://react-icons.github.io/react-icons/)

## Development Commands

```bash
# Start dev server
npm run dev

# Build production
npm run build

# Start production server
npm run start

# Run linter
npm run lint

# Type checking
npm run type-check

# Format code
npm run format
```

## License

Same as parent project

## Support

For issues, see main project documentation.
