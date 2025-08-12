import React, { useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Heart, Sparkles, Search, RefreshCw } from 'lucide-react';
import { ps99Api, Pet } from '@/services/ps99Api';

export const PetTracker: React.FC = () => {
  const [pets, setPets] = useState<Pet[]>([]);
  const [filteredPets, setFilteredPets] = useState<Pet[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [selectedRarity, setSelectedRarity] = useState<string>('all');

  useEffect(() => {
    fetchPets();
  }, []);

  useEffect(() => {
    filterPets();
  }, [pets, searchTerm, selectedRarity]);

  const fetchPets = async () => {
    setLoading(true);
    try {
      const petData = await ps99Api.getPets();
      setPets(petData);
    } catch (error) {
      console.error('Failed to fetch pets:', error);
    } finally {
      setLoading(false);
    }
  };

  const filterPets = () => {
    let filtered = pets.filter(pet => pet && pet.configName); // Filter out invalid pets

    if (searchTerm) {
      filtered = filtered.filter(pet =>
        pet?.configName?.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    if (selectedRarity !== 'all') {
      filtered = filtered.filter(pet =>
        pet?.configData?.rarity?.toLowerCase() === selectedRarity.toLowerCase()
      );
    }

    setFilteredPets(filtered.slice(0, 20)); // Limit to 20 for performance
  };

  const getRarityColor = (rarity?: string) => {
    switch (rarity?.toLowerCase()) {
      case 'common': return 'bg-gray-500';
      case 'uncommon': return 'bg-green-500';
      case 'rare': return 'bg-blue-500';
      case 'epic': return 'bg-purple-500';
      case 'legendary': return 'bg-yellow-500';
      case 'mythical': return 'bg-red-500';
      default: return 'bg-gray-400';
    }
  };

  const rarities = ['all', 'common', 'uncommon', 'rare', 'epic', 'legendary', 'mythical'];

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Heart className="w-5 h-5 text-pink-500" />
          Pet Tracker
          <Button
            variant="outline"
            size="sm"
            onClick={fetchPets}
            disabled={loading}
            className="ml-auto"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex flex-col sm:flex-row gap-2">
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search pets..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-9"
            />
          </div>
          <select
            value={selectedRarity}
            onChange={(e) => setSelectedRarity(e.target.value)}
            className="px-3 py-2 border rounded-md bg-background"
          >
            {rarities.map(rarity => (
              <option key={rarity} value={rarity}>
                {rarity.charAt(0).toUpperCase() + rarity.slice(1)}
              </option>
            ))}
          </select>
        </div>

        {loading ? (
          <div className="text-center py-8">Loading pets...</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {filteredPets.map((pet, index) => (
              <div
                key={`${pet.configName}-${index}`}
                className="p-3 border rounded-lg hover:shadow-md transition-shadow bg-card"
              >
                <div className="flex items-start justify-between mb-2">
                  <h4 className="font-semibold text-sm truncate flex-1">
                    {pet?.configName || 'Unknown Pet'}
                  </h4>
                  {pet?.configData?.huge && (
                    <Sparkles className="w-4 h-4 text-yellow-500 ml-1" />
                  )}
                </div>
                
                <div className="space-y-1">
                  {pet?.configData?.rarity && (
                    <Badge
                      variant="secondary"
                      className={`text-white ${getRarityColor(pet.configData.rarity)}`}
                    >
                      {pet.configData.rarity}
                    </Badge>
                  )}
                  
                  {pet?.configData?.indexDesc && (
                    <p className="text-xs text-muted-foreground">
                      Found in: {pet.configData.indexDesc}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {!loading && filteredPets.length === 0 && (
          <div className="text-center py-8 text-muted-foreground">
            No pets found matching your criteria
          </div>
        )}
      </CardContent>
    </Card>
  );
};