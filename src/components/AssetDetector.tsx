import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Bell, BellRing, Eye, Package, RefreshCw, AlertTriangle } from 'lucide-react';
import { ps99Api, Collection } from '@/services/ps99Api';
import { toast } from '@/hooks/use-toast';

interface AssetChange {
  type: 'pet' | 'egg';
  name: string;
  action: 'added' | 'removed';
  timestamp: Date;
}

export const AssetDetector: React.FC = () => {
  const [collections, setCollections] = useState<Collection | null>(null);
  const [previousCollections, setPreviousCollections] = useState<Collection | null>(null);
  const [recentChanges, setRecentChanges] = useState<AssetChange[]>([]);
  const [monitoring, setMonitoring] = useState(false);
  const [loading, setLoading] = useState(true);
  const [lastCheck, setLastCheck] = useState<Date>(new Date());

  useEffect(() => {
    fetchCollections();
  }, []);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (monitoring) {
      interval = setInterval(() => {
        checkForChanges();
      }, 30000); // Check every 30 seconds
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [monitoring, collections]);

  const fetchCollections = async () => {
    setLoading(true);
    try {
      const data = await ps99Api.getCollections();
      setCollections(data);
      setLastCheck(new Date());
    } catch (error) {
      console.error('Failed to fetch collections:', error);
      toast({
        title: "Error",
        description: "Failed to fetch asset data",
        variant: "destructive"
      });
    } finally {
      setLoading(false);
    }
  };

  const checkForChanges = async () => {
    if (!collections) return;

    try {
      const newData = await ps99Api.getCollections();
      const changes: AssetChange[] = [];

      // Check for new pets
      const newPets = newData.pets.filter(pet => 
        !collections.pets.some(oldPet => oldPet.configName === pet.configName)
      );
      
      // Check for removed pets
      const removedPets = collections.pets.filter(pet => 
        !newData.pets.some(newPet => newPet.configName === pet.configName)
      );

      // Check for new eggs
      const newEggs = newData.eggs.filter(egg => 
        !collections.eggs.some(oldEgg => oldEgg.configName === egg.configName)
      );

      // Check for removed eggs
      const removedEggs = collections.eggs.filter(egg => 
        !newData.eggs.some(newEgg => newEgg.configName === egg.configName)
      );

      // Add changes to array
      newPets.forEach(pet => {
        changes.push({
          type: 'pet',
          name: pet.configName,
          action: 'added',
          timestamp: new Date()
        });
      });

      removedPets.forEach(pet => {
        changes.push({
          type: 'pet',
          name: pet.configName,
          action: 'removed',
          timestamp: new Date()
        });
      });

      newEggs.forEach(egg => {
        changes.push({
          type: 'egg',
          name: egg.configName,
          action: 'added',
          timestamp: new Date()
        });
      });

      removedEggs.forEach(egg => {
        changes.push({
          type: 'egg',
          name: egg.configName,
          action: 'removed',
          timestamp: new Date()
        });
      });

      if (changes.length > 0) {
        setRecentChanges(prev => [...changes, ...prev].slice(0, 10)); // Keep last 10 changes
        
        // Show notifications for new changes
        changes.forEach(change => {
          toast({
            title: `New ${change.type} ${change.action}!`,
            description: change.name,
            duration: 5000
          });
        });
      }

      setPreviousCollections(collections);
      setCollections(newData);
      setLastCheck(new Date());
    } catch (error) {
      console.error('Failed to check for changes:', error);
    }
  };

  const toggleMonitoring = () => {
    setMonitoring(!monitoring);
    if (!monitoring) {
      toast({
        title: "Asset monitoring started",
        description: "You'll be notified of any new pets or eggs",
      });
    } else {
      toast({
        title: "Asset monitoring stopped",
        description: "No longer checking for new assets",
      });
    }
  };

  const getChangeIcon = (change: AssetChange) => {
    if (change.action === 'added') {
      return <Package className="w-4 h-4 text-green-500" />;
    }
    return <AlertTriangle className="w-4 h-4 text-red-500" />;
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Eye className="w-5 h-5 text-purple-500" />
          Asset Detector
          <div className="ml-auto flex items-center gap-2">
            <Button
              variant={monitoring ? "destructive" : "default"}
              size="sm"
              onClick={toggleMonitoring}
              disabled={loading}
            >
              {monitoring ? (
                <>
                  <BellRing className="w-4 h-4 mr-2" />
                  Stop Monitoring
                </>
              ) : (
                <>
                  <Bell className="w-4 h-4 mr-2" />
                  Start Monitoring
                </>
              )}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={fetchCollections}
              disabled={loading}
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </Button>
          </div>
        </CardTitle>
        <div className="text-sm text-muted-foreground">
          Last checked: {lastCheck.toLocaleTimeString()}
          {monitoring && (
            <Badge variant="secondary" className="ml-2">
              <div className="w-2 h-2 bg-green-500 rounded-full mr-1 animate-pulse" />
              Monitoring Active
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        {collections && (
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div className="text-center p-4 bg-muted/50 rounded-lg">
              <div className="text-2xl font-bold text-blue-500">
                {collections.pets.length}
              </div>
              <div className="text-sm text-muted-foreground">Total Pets</div>
            </div>
            <div className="text-center p-4 bg-muted/50 rounded-lg">
              <div className="text-2xl font-bold text-green-500">
                {collections.eggs.length}
              </div>
              <div className="text-sm text-muted-foreground">Total Eggs</div>
            </div>
          </div>
        )}

        {recentChanges.length > 0 && (
          <div className="space-y-2">
            <h3 className="font-semibold">Recent Changes</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {recentChanges.map((change, index) => (
                <div
                  key={`${change.name}-${change.timestamp.getTime()}-${index}`}
                  className="flex items-center gap-3 p-2 border rounded-lg bg-muted/30"
                >
                  {getChangeIcon(change)}
                  <div className="flex-1">
                    <div className="font-medium">{change.name}</div>
                    <div className="text-xs text-muted-foreground">
                      {change.type} {change.action} at {change.timestamp.toLocaleTimeString()}
                    </div>
                  </div>
                  <Badge
                    variant={change.action === 'added' ? 'default' : 'destructive'}
                    className="text-xs"
                  >
                    {change.action}
                  </Badge>
                </div>
              ))}
            </div>
          </div>
        )}

        {recentChanges.length === 0 && !loading && (
          <div className="text-center py-8 text-muted-foreground">
            No recent changes detected. Start monitoring to track new assets.
          </div>
        )}
      </CardContent>
    </Card>
  );
};