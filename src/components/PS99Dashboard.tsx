import React from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Trophy, Heart, Calculator, Eye, Gamepad2, Download } from 'lucide-react';
import { LeaderboardTracker } from './LeaderboardTracker';
import { PetTracker } from './PetTracker';
import { EggOddsCalculator } from './EggOddsCalculator';
import { AssetDetector } from './AssetDetector';
import { DownloadTool } from './DownloadTool';

export const PS99Dashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-blue-50 to-pink-50 dark:from-gray-900 dark:via-purple-900 dark:to-blue-900 p-4">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <Card className="border-2 border-purple-200 dark:border-purple-800 shadow-lg">
          <CardHeader className="text-center">
            <CardTitle className="flex items-center justify-center gap-3 text-3xl font-bold bg-gradient-to-r from-purple-600 to-blue-600 bg-clip-text text-transparent">
              <Gamepad2 className="w-8 h-8 text-purple-600" />
              Pet Simulator 99 Companion
            </CardTitle>
            <p className="text-muted-foreground mt-2">
              Real-time leaderboard tracking, pet odds, and asset detection for PS99
            </p>
          </CardHeader>
        </Card>

        {/* Main Dashboard */}
        <Tabs defaultValue="leaderboard" className="w-full">
          <TabsList className="grid w-full grid-cols-5 h-12 bg-white/50 dark:bg-gray-800/50 backdrop-blur-sm">
            <TabsTrigger 
              value="leaderboard" 
              className="flex items-center gap-2 data-[state=active]:bg-purple-100 data-[state=active]:text-purple-700 dark:data-[state=active]:bg-purple-900 dark:data-[state=active]:text-purple-300"
            >
              <Trophy className="w-4 h-4" />
              <span className="hidden sm:inline">Leaderboard</span>
            </TabsTrigger>
            <TabsTrigger 
              value="pets"
              className="flex items-center gap-2 data-[state=active]:bg-pink-100 data-[state=active]:text-pink-700 dark:data-[state=active]:bg-pink-900 dark:data-[state=active]:text-pink-300"
            >
              <Heart className="w-4 h-4" />
              <span className="hidden sm:inline">Pets</span>
            </TabsTrigger>
            <TabsTrigger 
              value="odds"
              className="flex items-center gap-2 data-[state=active]:bg-blue-100 data-[state=active]:text-blue-700 dark:data-[state=active]:bg-blue-900 dark:data-[state=active]:text-blue-300"
            >
              <Calculator className="w-4 h-4" />
              <span className="hidden sm:inline">Egg Odds</span>
            </TabsTrigger>
            <TabsTrigger 
              value="assets"
              className="flex items-center gap-2 data-[state=active]:bg-green-100 data-[state=active]:text-green-700 dark:data-[state=active]:bg-green-900 dark:data-[state=active]:text-green-300"
            >
              <Eye className="w-4 h-4" />
              <span className="hidden sm:inline">Assets</span>
            </TabsTrigger>
            <TabsTrigger 
              value="download"
              className="flex items-center gap-2 data-[state=active]:bg-orange-100 data-[state=active]:text-orange-700 dark:data-[state=active]:bg-orange-900 dark:data-[state=active]:text-orange-300"
            >
              <Download className="w-4 h-4" />
              <span className="hidden sm:inline">Download</span>
            </TabsTrigger>
          </TabsList>

          <div className="mt-6">
            <TabsContent value="leaderboard" className="space-y-4">
              <LeaderboardTracker />
            </TabsContent>

            <TabsContent value="pets" className="space-y-4">
              <PetTracker />
            </TabsContent>

            <TabsContent value="odds" className="space-y-4">
              <EggOddsCalculator />
            </TabsContent>

            <TabsContent value="assets" className="space-y-4">
              <AssetDetector />
            </TabsContent>

            <TabsContent value="download" className="space-y-4">
              <DownloadTool />
            </TabsContent>
          </div>
        </Tabs>

        {/* Footer */}
        <Card className="border border-gray-200 dark:border-gray-800">
          <CardContent className="pt-6">
            <div className="text-center text-sm text-muted-foreground">
              <p>
                Powered by{' '}
                <a 
                  href="https://biggamesapi.io" 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-purple-600 hover:text-purple-700 font-medium"
                >
                  Big Games API
                </a>
                {' '}• Real-time data updates every 30 seconds
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};