# Pet Simulator 99 Companion App

A real-time companion application for Pet Simulator 99 that provides leaderboard tracking, pet information, egg odds calculation, and asset detection.

## Features

### 🏆 Leaderboard Tracker
- Real-time player rankings and scores
- Clan battle detection and status
- Automatic updates every minute
- Rank change indicators

### 🐾 Pet Tracker  
- Browse all available pets from PS99
- Search and filter by rarity
- View pet locations and details
- Real-time data from Big Games API

### 🥚 Egg Odds Calculator
- Calculate hatching chances for any egg
- Multiple display formats:
  - Percentage (e.g., 0.05%)
  - Odds ratio (e.g., 1 in 2,000)
- Rarity-based color coding
- Real-time egg data

### 👁️ Asset Detector
- Monitor for new pets and eggs
- Real-time notifications
- Change history tracking
- Automatic background monitoring

## API Integration

This app uses the official Big Games API:
- **Base URL**: `https://biggamesapi.io/api`
- **Endpoints**:
  - `/collection/pets` - Pet data
  - `/collection/eggs` - Egg data  
  - `/collections` - Combined data

## Technical Features

- **Real-time Updates**: Data refreshes every 30 seconds
- **Caching**: Smart caching to reduce API calls
- **Responsive Design**: Works on desktop and mobile
- **Toast Notifications**: Real-time alerts for new assets
- **Dark Mode**: Full dark/light theme support

## Usage

1. **Leaderboard**: View current player rankings and clan battle status
2. **Pet Tracker**: Search for specific pets or browse by rarity
3. **Egg Odds**: Select an egg to see detailed hatching probabilities
4. **Asset Detector**: Enable monitoring to get notified of new content

## Development

Built with:
- React + TypeScript
- Tailwind CSS
- Shadcn/ui components
- Big Games API integration

The app automatically handles API rate limiting and provides fallback data when needed.