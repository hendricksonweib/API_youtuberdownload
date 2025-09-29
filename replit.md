# Overview

This is a YouTube playlist downloader application that allows users to download audio from YouTube playlists. The system consists of a FastAPI backend that handles video downloading using yt-dlp, and a React frontend built with Vite that provides a user interface for submitting playlist URLs and receiving the downloaded files.

## Recent Changes (September 29, 2025)
- Implemented complete fullstack application with Python 3.11 backend and React frontend
- Configured FastAPI endpoint at `/download` for playlist processing
- Integrated yt-dlp with FFmpeg for high-quality MP3 conversion (320kbps)
- Created React UI with progress tracking and download functionality
- Fixed API communication using Vite proxy to route `/api` requests to backend port 8000
- Configured `allowedHosts: true` in Vite for Replit domain compatibility
- Configured both backend (port 8000) and frontend (port 5000) workflows
- Added automatic temporary file cleanup after 5 seconds

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Framework**: React 19 with Vite as the build tool and development server

**Decision rationale**: Vite provides fast hot module replacement (HMR) and optimized builds for modern React applications. React 19 is used for building the interactive user interface.

**Key components**:
- Single-page application with a form-based interface for URL input
- Axios for HTTP client communication with the backend API
- ESLint configured for code quality with React-specific rules
- Development server configured to run on port 5000 with host `0.0.0.0` for external access

**Styling approach**: CSS modules with a dark theme design system

## Backend Architecture

**Framework**: FastAPI (Python web framework)

**Decision rationale**: FastAPI provides async support, automatic API documentation, and built-in request validation, making it ideal for handling potentially long-running download operations.

**Core functionality**:
- RESTful API endpoint (`/download`) that accepts playlist URLs
- Asynchronous request handling to manage concurrent downloads
- File system operations for temporary storage and cleanup
- Response streaming for file delivery

**File handling strategy**:
- Downloads stored in temporary directory (`temp_downloads`)
- Unique timestamp-based folder naming to prevent conflicts
- Filename sanitization to handle special characters
- ZIP file creation for bundling multiple downloads

**CORS configuration**: Wildcard origin access (`*`) enabled for development/testing purposes

## Media Processing

**Library**: yt-dlp (YouTube download library)

**Processing pipeline**:
1. Accept playlist URL from frontend
2. Extract audio in best available quality (`bestaudio/best` format)
3. Convert audio to MP3 format at 320kbps bitrate using FFmpeg post-processor
4. Clean and sanitize filenames for cross-platform compatibility
5. Create ZIP archive containing all MP3 files
6. Stream ZIP file to frontend for download
7. Automatic cleanup of temporary files after 5 seconds

**File naming**: Implements character sanitization removing invalid filesystem characters and truncating to 200 characters maximum

# External Dependencies

## Core Backend Dependencies
- **FastAPI** (v0.115.0): Web framework for building the REST API
- **Uvicorn** (v0.31.0): ASGI server for running the FastAPI application
- **yt-dlp** (v2024.8.6): YouTube video/audio downloader and extractor
- **aiofiles** (v24.1.0): Async file operations support
- **python-multipart** (v0.0.12): Multipart form data parsing

## Core Frontend Dependencies
- **React** (v19.1.1): UI library for building the interface
- **React-DOM** (v19.1.1): React rendering for web
- **Axios** (v1.12.2): HTTP client for API requests
- **Vite** (v7.1.7): Build tool and development server

## Development Tools
- **ESLint** (v9.36.0): Code linting for JavaScript/React
- **@vitejs/plugin-react** (v5.0.3): Official Vite plugin for React support

## External Services
- **YouTube**: Primary data source for playlist and video content extraction via yt-dlp

## Infrastructure Requirements
- Python runtime environment for backend
- Node.js runtime for frontend build and development
- File system access for temporary storage operations
- Network access for YouTube content fetching