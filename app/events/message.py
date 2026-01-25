from time import time

from slack_bolt.async_app import AsyncAck
from slack_bolt.async_app import AsyncSay
from slack_sdk.web.async_client import AsyncWebClient

from app.config import config
from app.utils.s3 import upload_file


async def message_handler(
    client: AsyncWebClient, say: AsyncSay, body: dict, ack: AsyncAck
):
    from app.env import env

    await ack()
    event = body["event"]
    user = event["user"]
    channel = event["channel"]
    thread_ts = event["ts"]

    subtype = event.get("subtype")
    if subtype != "file_share":
        return await client.reactions_add(
            channel=channel, timestamp=thread_ts, name=config.slack.emojis.no_file
        )

    if user not in config.slack.whitelisted_users:
        await client.reactions_add(
            channel=channel, timestamp=thread_ts, name=config.slack.emojis.no_permission
        )

        return await client.chat_postMessage(
            text=f"hey, you can't do that! talk to <@{config.slack.maintainer_id}> if you think it's a mistake",
            channel=channel,
            thread_ts=thread_ts,
        )

    files = [f for f in event.get("files", []) if f.get("mode") == "hosted"]
    file_maps = [{"url_private": f["url_private"], "name": f["name"]} for f in files]

    headers = {
        "Authorization": f"Bearer {config.slack.bot_token}",
    }
    for f in file_maps:
        url = f.get("url_private")

        if not url:
            await client.reactions_add(
                channel=channel,
                timestamp=thread_ts,
                name=config.slack.emojis.lookup_error,
            )
            return await client.chat_postMessage(
                channel=channel, text="Failed to find file info!"
            )

        async with env.http.get(url, headers=headers) as resp:
            file_blob = await resp.read()
            object_name = f"{int(time())}-{f.get('name', 'file')}"

            res = upload_file(file_blob, object_name)
            url = f"{config.base_url}/cdn/{object_name}"
            await client.reactions_add(
                channel=channel,
                timestamp=thread_ts,
                name=config.slack.emojis.success if res else config.slack.emojis.error,
            )
            await client.chat_postMessage(
                channel=channel,
                text=f"yay, uploaded!\n{url}"
                if res
                else "oop, check the logs - something went wrong.",
                thread_ts=thread_ts,
            )
