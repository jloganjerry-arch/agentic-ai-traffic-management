import { useMutation, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '../client';
import { ENDPOINTS } from '../endpoints';

export function useHardwareOverride() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ direction = 'North', state = 'GREEN', duration = 30 }) => {
      const res = await apiClient.post(ENDPOINTS.HARDWARE_OVERRIDE, null, {
        params: { direction, state, duration },
      });
      return res.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['hardwareStatus'] });
    },
  });
}
