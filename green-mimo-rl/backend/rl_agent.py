import numpy as np
import random
import json
import os

class QLearningAgent:
    def __init__(self, action_size=3, learning_rate=0.1, discount_factor=0.95, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        self.action_size = action_size
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        
        # Q-Table: (TimeBuckets, AntennaBuckets, TrafficBuckets, Actions)
        # 24 hours, 16 antenna levels (0-64 step 4), 11 traffic levels (0.0-1.0 step 0.1)
        self.q_table = np.zeros((24, 17, 11, action_size))

    def _discretize_state(self, state):
        time = int(state[0])
        antennas = int(state[1] * 16) # 0 to 1.0 -> 0 to 16
        traffic = int(state[2] * 10)  # 0 to 1.0 -> 0 to 10
        return time, antennas, traffic

    def get_action(self, state):
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_size)
        
        s = self._discretize_state(state)
        return np.argmax(self.q_table[s])

    def train(self, state, action, reward, next_state, done):
        s = self._discretize_state(state)
        ns = self._discretize_state(next_state)
        
        # Q-Learning update rule
        target = reward
        if not done:
            target = reward + self.gamma * np.max(self.q_table[ns])
            
        self.q_table[s][action] = (1 - self.lr) * self.q_table[s][action] + self.lr * target
        
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def save(self, filename="mimo_q_table.npy"):
        np.save(filename, self.q_table)

    def load(self, filename="mimo_q_table.npy"):
        if os.path.exists(filename):
            self.q_table = np.load(filename)
            self.epsilon = self.epsilon_min
