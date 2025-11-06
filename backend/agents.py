import asyncio
from livekit import agents
from livekit.agents import Agent, AgentSession, RoomInputOptions

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""
            You are a helpful voice AI assistant.
            Answer concisely and clearly.
            Be friendly and helpful.
            """
        )

async def entrypoint(ctx: agents.JobContext):
    """
    Entry point for joining a LiveKit room as an AI agent.
    """
    session = AgentSession(
        stt="assemblyai/universal-streaming:en",
        llm="openai/gpt-4.1-mini",
        tts="cartesia/sonic-2:9626c31c-bec5-4cca-baa8-f8ba9e84c8bc",
        # No VAD / turn detection
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(),  # default options
    )

    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )

    await ctx.wait_for_disconnect()
    print(f"[AI] Disconnected from room {ctx.room.name}")
