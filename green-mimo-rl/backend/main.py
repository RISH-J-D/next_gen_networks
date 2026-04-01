from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mimo_env import MimoEnv
from rl_agent import QLearningAgent
import numpy as np

app = FastAPI()

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global simulation state
env = MimoEnv(max_antennas=64)
agent = QLearningAgent()
current_state = env.reset()

@app.get("/status")
def get_status():
    global current_state
    time_of_day, active_pct, traffic = current_state
    return {
        "time_of_day": int(time_of_day),
        "active_antennas": int(env.active_antennas),
        "max_antennas": int(env.max_antennas),
        "traffic_load": float(traffic),
        "power_usage_watts": int(env.active_antennas * 50), # Mock 50W per antenna
        "energy_saved_pct": float((env.max_antennas - env.active_antennas) / env.max_antennas * 100),
        "user_sinr": float((env.active_antennas / (traffic + 0.05)) * 0.2)
    }

@app.post("/step")
def simulation_step():
    global current_state
    action = agent.get_action(current_state)
    next_state, reward, done, info = env.step(action)
    
    agent.train(current_state, action, reward, next_state, done)
    current_state = next_state
    
    if done:
        current_state = env.reset()
        
    return {
        "action": int(action),
        "reward": float(reward),
        "info": info
    }

@app.post("/train")
def train_agent(episodes: int = 100):
    for _ in range(episodes):
        state = env.reset()
        done = False
        while not done:
            action = agent.get_action(state)
            next_state, reward, done, _ = env.step(action)
            agent.train(state, action, reward, next_state, done)
            state = next_state
    return {"message": f"Trained for {episodes} episodes"}

@app.post("/reset")
def reset_simulation():
    global current_state
    current_state = env.reset()
    return {"message": "Simulation reset"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
