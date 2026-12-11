import asyncio
import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BUILD_SCRIPT = r"C:\Users\giris\attendance-enclosure\blender_build.py"


def text_of(result):
    parts = []
    for item in result.content:
        if getattr(item, "type", None) == "text":
            parts.append(item.text)
    return "\n".join(parts) if parts else str(result)


async def main():
    env = dict(os.environ)
    env.update({
        "PYTHONIOENCODING": "utf-8",
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876",
    })
    params = StdioServerParameters(
        command="py",
        args=["-m", "blender_mcp"],
        env=env,
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("MCP_SERVER", "blender-mcp")
            print("TOOLS", [t.name for t in tools.tools])

            with open(BUILD_SCRIPT, "r", encoding="utf-8") as handle:
                code = handle.read()

            result = await session.call_tool(
                "execute_blender_code",
                {
                    "code": code,
                    "user_prompt": "Build the ESP32/R307 attendance enclosure and save the .blend file",
                },
            )
            print("EXECUTE_RESULT", text_of(result))

            info = await session.call_tool("get_scene_info", {})
            print("SCENE_INFO", text_of(info))


if __name__ == "__main__":
    asyncio.run(main())
