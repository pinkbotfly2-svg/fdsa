const BASE_URL = 'https://biggamesapi.io/api';

export interface Pet {
  configName: string;
  configData: {
    indexDesc?: string;
    rarity?: string;
    huge?: boolean;
    goldenThumbnail?: string;
  };
}

export interface Egg {
  configName: string;
  configData: {
    pets?: Array<{
      name: string;
      chance: number;
    }>;
  };
}

export interface Collection {
  pets: Pet[];
  eggs: Egg[];
  lastUpdated: string;
}

class PS99Api {
  private cache = new Map<string, { data: any; timestamp: number }>();
  private readonly CACHE_DURATION = 30000; // 30 seconds

  private async fetchWithCache<T>(endpoint: string): Promise<T> {
    const now = Date.now();
    const cached = this.cache.get(endpoint);
    
    if (cached && now - cached.timestamp < this.CACHE_DURATION) {
      return cached.data;
    }

    try {
      const response = await fetch(`${BASE_URL}${endpoint}`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      
      const data = await response.json();
      this.cache.set(endpoint, { data, timestamp: now });
      return data;
    } catch (error) {
      console.error(`PS99 API Error (${endpoint}):`, error);
      throw error;
    }
  }

  async getPets(): Promise<Pet[]> {
    const data = await this.fetchWithCache<{ data: Pet[] }>('/collection/pets');
    return (data?.data || []).filter(pet => pet && pet.configName);
  }

  async getEggs(): Promise<Egg[]> {
    const data = await this.fetchWithCache<{ data: Egg[] }>('/collection/eggs');
    return (data?.data || []).filter(egg => egg && egg.configName);
  }

  async getCollections(): Promise<Collection> {
    const data = await this.fetchWithCache<{ data: Collection }>('/collections');
    const result = data?.data || { pets: [], eggs: [], lastUpdated: new Date().toISOString() };
    return {
      pets: (result.pets || []).filter(pet => pet && pet.configName),
      eggs: (result.eggs || []).filter(egg => egg && egg.configName),
      lastUpdated: result.lastUpdated || new Date().toISOString()
    };
  }

  formatChance(decimal: number): { percent: string; oneInX: string } {
    const percent = `${(decimal * 100).toFixed(2)}%`;
    const oneInX = `1 in ${Math.floor(1 / decimal).toLocaleString()}`;
    return { percent, oneInX };
  }
}

export const ps99Api = new PS99Api();