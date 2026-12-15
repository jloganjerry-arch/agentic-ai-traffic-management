import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../client';
import { ENDPOINTS } from '../endpoints';

export function useSimulationControl() {
  const queryClient = useQueryClient();

  const configQuery = useQuery({
    queryKey: ['simulationConfig'],
    queryFn: async () => {
      const res = await apiClient.get(ENDPOINTS.SIMULATION_CONFIG);
      return res.data;
    },
    refetchInterval: 5000,
    refetchOnWindowFocus: false,
  });

  const switchConfig = useMutation({
    mutationFn: async (configId) => {
      const res = await apiClient.post(ENDPOINTS.SIMULATION_CONFIG, { config_id: configId });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['simulationConfig'] });
      queryClient.invalidateQueries({ queryKey: ['approachData'] });
      queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
    },
  });

  const updateControl = useMutation({
    mutationFn: async ({ simSpeed, paused }) => {
      const payload = {};
      if (simSpeed !== undefined) payload.sim_speed = simSpeed;
      if (paused !== undefined) payload.paused = paused;
      const res = await apiClient.post(ENDPOINTS.SIMULATION_CONTROL, payload);
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['simulationConfig'] });
    },
  });

  return {
    ...configQuery,
    switchConfig,
    updateControl,
  };
}
