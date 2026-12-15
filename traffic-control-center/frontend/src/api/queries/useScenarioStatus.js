import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../client';
import { ENDPOINTS } from '../endpoints';

export function useScenarioStatus() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: ['scenarioStatus'],
    queryFn: async () => {
      const res = await apiClient.get(ENDPOINTS.SCENARIO);
      return res.data;
    },
    refetchInterval: 3000,
  });

  const injectScenario = useMutation({
    mutationFn: async ({ scenario, approach = 'North', intensity = 1.5, details = {} }) => {
      const res = await apiClient.post(ENDPOINTS.SCENARIO, {
        scenario,
        approach,
        intensity,
        details,
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['scenarioStatus'] });
      queryClient.invalidateQueries({ queryKey: ['trafficOverview'] });
      queryClient.invalidateQueries({ queryKey: ['signalStatus'] });
      queryClient.invalidateQueries({ queryKey: ['aiDecision'] });
    },
  });

  return { ...query, injectScenario };
}
