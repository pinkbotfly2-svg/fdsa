import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Egg, Calculator, Percent, Hash, RefreshCw } from 'lucide-react';
import { ps99Api, Egg as EggType } from '@/services/ps99Api';

interface HatchChance {
  petName: string;
  chance: number;
  formatted: {
    percent: string;
    oneInX: string;
  };
  rarity?: string;
}

export const EggOddsCalculator: React.FC = () => {
  const [eggs, setEggs] = useState<EggType[]>([]);
  const [selectedEgg, setSelectedEgg] = useState<string>('');
  const [hatchChances, setHatchChances] = useState<HatchChance[]>([]);
  const [loading, setLoading] = useState(true);
  const [calculating, setCalculating] = useState(false);

  useEffect(() => {
    fetchEggs();
  }, []);

  const fetchEggs = async () => {
    setLoading(true);
    try {
      const eggData = await ps99Api.getEggs();
      setEggs(eggData);
      if (eggData.length > 0) {
        setSelectedEgg(eggData[0].configName);
      }
    } catch (error) {
      console.error('Failed to fetch eggs:', error);
    } finally {
      setLoading(false);
    }
  };

  const calculateOdds = async () => {
    if (!selectedEgg) return;
    
    setCalculating(true);
    try {
      const egg = eggs.find(e => e.configName === selectedEgg);
      if (!egg?.configData?.pets) return;

      const chances: HatchChance[] = (egg.configData.pets || [])
        .filter(pet => pet && pet.name && typeof pet.chance === 'number')
        .map(pet => ({
        petName: pet.name || 'Unknown Pet',
        chance: pet.chance || 0,
        formatted: ps99Api.formatChance((pet.chance || 0) / 100), // Convert percentage to decimal
        rarity: getRarityFromChance(pet.chance || 0)
      }));

      // Sort by chance (rarest first)
      chances.sort((a, b) => a.chance - b.chance);
      setHatchChances(chances);
    } catch (error) {
      console.error('Failed to calculate odds:', error);
    } finally {
      setCalculating(false);
    }
  };

  const getRarityFromChance = (chance: number): string => {
    if (chance >= 50) return 'Common';
    if (chance >= 20) return 'Uncommon';
    if (chance >= 5) return 'Rare';
    if (chance >= 1) return 'Epic';
    if (chance >= 0.1) return 'Legendary';
    return 'Mythical';
  };

  const getRarityColor = (rarity: string) => {
    switch (rarity.toLowerCase()) {
      case 'common': return 'bg-gray-500';
      case 'uncommon': return 'bg-green-500';
      case 'rare': return 'bg-blue-500';
      case 'epic': return 'bg-purple-500';
      case 'legendary': return 'bg-yellow-500';
      case 'mythical': return 'bg-red-500';
      default: return 'bg-gray-400';
    }
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Calculator className="w-5 h-5 text-blue-500" />
          Egg Odds Calculator
          <Button
            variant="outline"
            size="sm"
            onClick={fetchEggs}
            disabled={loading}
            className="ml-auto"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex gap-2">
          <select
            value={selectedEgg}
            onChange={(e) => setSelectedEgg(e.target.value)}
            className="flex-1 px-3 py-2 border rounded-md bg-background"
            disabled={loading}
          >
            {eggs.map(egg => (
              <option key={egg.configName} value={egg.configName}>
                {egg.configName}
              </option>
            ))}
          </select>
          <Button
            onClick={calculateOdds}
            disabled={!selectedEgg || calculating}
            className="px-6"
          >
            {calculating ? (
              <RefreshCw className="w-4 h-4 animate-spin" />
            ) : (
              <>
                <Egg className="w-4 h-4 mr-2" />
                Calculate
              </>
            )}
          </Button>
        </div>

        {hatchChances.length > 0 && (
          <div className="space-y-2">
            <h3 className="font-semibold text-lg">Hatch Chances for {selectedEgg}</h3>
            <div className="grid gap-2">
              {hatchChances.map((chance, index) => (
                <div
                  key={`${chance.petName}-${index}`}
                  className="flex items-center justify-between p-3 border rounded-lg bg-muted/30"
                >
                  <div className="flex items-center gap-3">
                    <div className="font-medium">{chance.petName}</div>
                    {chance.rarity && (
                      <Badge
                        variant="secondary"
                        className={`text-white text-xs ${getRarityColor(chance.rarity)}`}
                      >
                        {chance.rarity}
                      </Badge>
                    )}
                  </div>
                  <div className="text-right space-y-1">
                    <div className="flex items-center gap-2 text-sm">
                      <Percent className="w-3 h-3" />
                      <span className="font-mono">{chance.formatted.percent}</span>
                    </div>
                    <div className="flex items-center gap-2 text-xs text-muted-foreground">
                      <Hash className="w-3 h-3" />
                      <span className="font-mono">{chance.formatted.oneInX}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {!loading && eggs.length === 0 && (
          <div className="text-center py-8 text-muted-foreground">
            No eggs data available
          </div>
        )}
      </CardContent>
    </Card>
  );
};