from time import time
from slack_bolt.async_app import AsyncAck, AsyncSay
from slack_sdk.web.async_client import AsyncWebClient
from app.config import config
from app.utils.s3 import upload_file


async def message_handler(client: AsyncWebClient, say: AsyncSay, body: dict, ack: AsyncAck):
    from app.env import env
    await ack()
    event = body["event"]
    
    subtype = event.get("subtype")
    if subtype != "file_share":
        return
    
    user = event["user"]
    files = [f for f in event.get("files", []) if f.get("mode") == "hosted"]
    file_maps = [{
        "url_private": f["url_private"],
        "name": f["name"]
    } for f in files]
    
    channel = event["channel"]
    thread_ts = event["ts"]
    
    headers = {
        "Authorization": f"Bearer {config.slack.bot_token}",
    }
    for f in file_maps:
        url = f.get("url_private")
        
        if not url:
            return await client.chat_postMessage(
                channel=channel,
                text="Failed to find file info!"
            )
        
        async with env.http.get(url, headers=headers) as resp:
            file_blob = await resp.read()
            object_name = f.get("name") or f"upload_{int(time())}"
            
            res = upload_file(file_blob, object_name)
            url = f"{config.base_url}/cdn/{object_name}"
            await client.chat_postMessage(channel=channel, text=f"yay, uploaded!\n{url}" if res else "oop, check the logs - something went wrong.", thread_ts=thread_ts)
