import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../client';
import { ENDPOINTS } from '../endpoints';

export function useGlideSetup() {
  const queryClient = useQueryClient();

  const glideQuery = useQuery({
    queryKey: ['glideSetup'],
    queryFn: async () => {
      const res = await apiClient.get(ENDPOINTS.GLIDE);
      return res.data;
    },
    refetchInterval: 3000,
  });

  const updateGlide = useMutation({
    mutationFn: async (payload) => {
      const res = await apiClient.post(ENDPOINTS.GLIDE, payload);
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['glideSetup'] });
      queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
      queryClient.invalidateQueries({ queryKey: ['aiDecision'] });
    },
  });

  const setSignalMode = useMutation({
    mutationFn: async (mode) => {
      const res = await apiClient.post(ENDPOINTS.SIGNAL_MODE, { mode });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['glideSetup'] });
      queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
      queryClient.invalidateQueries({ queryKey: ['aiDecision'] });
    },
  });

  const manualOverride = useMutation({
    mutationFn: async ({ action, duration = 60 }) => {
      const res = await apiClient.post(ENDPOINTS.MANUAL_OVERRIDE, { action, duration });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
      queryClient.invalidateQueries({ queryKey: ['aiDecision'] });
    },
  });

  return {
    ...glideQuery,
    updateGlide,
    setSignalMode,
    manualOverride,
  };
}
