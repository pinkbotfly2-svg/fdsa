import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Trophy, Users, Clock, TrendingUp } from 'lucide-react';

interface LeaderboardEntry {
  rank: number;
  username: string;
  score: number;
  change: number;
}

interface ClanBattle {
  active: boolean;
  timeRemaining?: string;
  battleType?: string;
}

export const LeaderboardTracker: React.FC = () => {
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([]);
  const [clanBattle, setClanBattle] = useState<ClanBattle>({ active: false });
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  const mockLeaderboardData = (): LeaderboardEntry[] => [
    { rank: 1, username: "PetMaster99", score: 1250000, change: 2 },
    { rank: 2, username: "DiamondHunter", score: 980000, change: -1 },
    { rank: 3, username: "RainbowCollector", score: 875000, change: 1 },
    { rank: 4, username: "HugePetLord", score: 750000, change: 0 },
    { rank: 5, username: "GoldenTrader", score: 680000, change: 3 },
  ];

  useEffect(() => {
    const fetchLeaderboard = async () => {
      setLoading(true);
      try {
        // Simulate API call - replace with real PS99 leaderboard endpoint
        await new Promise(resolve => setTimeout(resolve, 1000));
        setLeaderboard(mockLeaderboardData());
        setClanBattle({ 
          active: Math.random() > 0.5, 
          timeRemaining: "2h 15m",
          battleType: "Diamond Clan vs Rainbow Clan"
        });
        setLastUpdate(new Date());
      } catch (error) {
        console.error('Failed to fetch leaderboard:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchLeaderboard();
    const interval = setInterval(fetchLeaderboard, 60000); // Update every minute
    return () => clearInterval(interval);
  }, []);

  const getRankChangeIcon = (change: number) => {
    if (change > 0) return <TrendingUp className="w-4 h-4 text-green-500" />;
    if (change < 0) return <TrendingUp className="w-4 h-4 text-red-500 rotate-180" />;
    return <div className="w-4 h-4" />;
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Trophy className="w-5 h-5 text-yellow-500" />
          PS99 Leaderboard Tracker
          {clanBattle.active && (
            <Badge variant="destructive" className="ml-2">
              <Users className="w-3 h-3 mr-1" />
              Clan Battle Active
            </Badge>
          )}
        </CardTitle>
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Clock className="w-4 h-4" />
          Last updated: {lastUpdate.toLocaleTimeString()}
        </div>
      </CardHeader>
      <CardContent>
        {clanBattle.active && (
          <div className="mb-4 p-3 bg-red-50 dark:bg-red-950 rounded-lg border border-red-200 dark:border-red-800">
            <div className="font-semibold text-red-800 dark:text-red-200">
              {clanBattle.battleType}
            </div>
            <div className="text-sm text-red-600 dark:text-red-300">
              Time remaining: {clanBattle.timeRemaining}
            </div>
          </div>
        )}
        
        <div className="space-y-2">
          {loading ? (
            <div className="text-center py-8">Loading leaderboard...</div>
          ) : (
            leaderboard.map((entry) => (
              <div
                key={entry.rank}
                className="flex items-center justify-between p-3 bg-muted/50 rounded-lg hover:bg-muted transition-colors"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center font-bold">
                    #{entry.rank}
                  </div>
                  <div>
                    <div className="font-semibold">{entry.username}</div>
                    <div className="text-sm text-muted-foreground">
                      {entry.score.toLocaleString()} points
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {getRankChangeIcon(entry.change)}
                  {entry.change !== 0 && (
                    <span className={`text-sm ${entry.change > 0 ? 'text-green-500' : 'text-red-500'}`}>
                      {Math.abs(entry.change)}
                    </span>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  );
};