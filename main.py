from agent import Agent
import asyncio

while True:
    agent = Agent()
    user_message = input("Что вы хотите сделать?: ")
    if user_message == "1":
        break
    asyncio.run(agent.run(user_message))
