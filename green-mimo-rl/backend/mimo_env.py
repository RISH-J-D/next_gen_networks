import numpy as np

class MimoEnv:
    def __init__(self, max_antennas=64, sinr_threshold=10.0):
        self.max_antennas = max_antennas
        self.sinr_threshold = sinr_threshold
        self.reset()

    def reset(self):
        self.time_step = 0
        self.active_antennas = self.max_antennas
        self.traffic_load = self._get_traffic_load(self.time_step)
        return self._get_state()

    def _get_traffic_load(self, step):
        # Sine wave simulating daily traffic (0.0 to 1.0)
        # Period = 24 steps (1 step = 1 hour)
        return 0.5 + 0.4 * np.sin(2 * np.pi * step / 24 - np.pi/2)

    def _get_state(self):
        return np.array([
            self.time_step % 24,
            self.active_antennas / self.max_antennas,
            self.traffic_load
        ])

    def step(self, action):
        """
        Actions:
        0: Deactivate 4 antennas
        1: Activate 4 antennas
        2: Keep current
        """
        if action == 0:
            self.active_antennas = max(8, self.active_antennas - 4)
        elif action == 1:
            self.active_antennas = min(self.max_antennas, self.active_antennas + 4)
        
        self.time_step += 1
        self.traffic_load = self._get_traffic_load(self.time_step)
        
        # Calculate SINR
        # Simplified model: SINR improves with more antennas and drops with more traffic
        # SINR ~ (antennas / traffic) * constant
        raw_sinr = (self.active_antennas / (self.traffic_load + 0.05)) * 0.2
        avg_sinr = min(30, max(0, raw_sinr))
        
        # Reward function
        # 1. Power saving reward (0 to 1)
        power_saved = (self.max_antennas - self.active_antennas) / self.max_antennas
        
        # 2. Penalty for low SINR
        sinr_penalty = 0
        if avg_sinr < self.sinr_threshold:
            sinr_penalty = (self.sinr_threshold - avg_sinr) * 2
            
        # 3. Penalty for coverage hole (if traffic is high but antennas are low)
        coverage_penalty = 0
        if self.traffic_load > (self.active_antennas / self.max_antennas):
            coverage_penalty = (self.traffic_load - (self.active_antennas / self.max_antennas)) * 5
            
        reward = (power_saved * 10) - sinr_penalty - coverage_penalty
        
        done = self.time_step >= 168 # 1 week of simulation
        
        info = {
            "sinr": avg_sinr,
            "power_usage": self.active_antennas,
            "traffic": self.traffic_load,
            "power_saved_pct": power_saved * 100
        }
        
        return self._get_state(), reward, done, info
