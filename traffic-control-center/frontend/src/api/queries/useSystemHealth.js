import { useQuery } from '@tanstack/react-query';
import { apiClient } from '../client';
import { ENDPOINTS } from '../endpoints';

export function useSystemHealth() {
  return useQuery({
    queryKey: ['systemHealth'],
    queryFn: async () => {
      const res = await apiClient.get(ENDPOINTS.SYSTEM_STATUS);
      return res.data;
    },
    refetchInterval: 3000,
  });
}
