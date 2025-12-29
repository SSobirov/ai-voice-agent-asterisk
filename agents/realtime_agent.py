import asyncio
import os
import uuid

from dotenv import load_dotenv
from livekit import agents, api as livekit_api, rtc
from livekit.agents import room_io
from livekit.protocol.room import ListParticipantsRequest, RoomParticipantIdentity
from livekit.protocol.sip import CreateSIPParticipantRequest
from livekit.plugins import openai

load_dotenv()


def env(name: str, default: str) -> str:
    return os.getenv(name, default)


# Core config (placeholders by default)
LIVEKIT_URL = env("LIVEKIT_URL", "ws://localhost:7880")
LIVEKIT_API_KEY = env("LIVEKIT_API_KEY", "YOUR_LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = env("LIVEKIT_API_SECRET", "YOUR_LIVEKIT_API_SECRET")

SIP_TRUNK_ID = env("SIP_TRUNK_ID", "ST_YOUR_TRUNK_ID")
SIP_FROM_NUMBER = env("SIP_FROM_NUMBER", "YOUR_OUTBOUND_CALLER_ID")

OPENAI_API_KEY = env("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")
REALTIME_MODEL = env("REALTIME_MODEL", "gpt-realtime")
REALTIME_VOICE = env("REALTIME_VOICE", "YOUR_VOICE_ID")

AGENT_NAME = env("AGENT_NAME", "AGENT_NAME")
ASSISTANT_NAME = env("ASSISTANT_NAME", "ASSISTANT_NAME")

COMPANY_NAME = env("COMPANY_NAME", "COMPANY_NAME")
COMPANY_ADDRESS = env("COMPANY_ADDRESS", "COMPANY_ADDRESS")
COMPANY_PHONE = env("COMPANY_PHONE", "COMPANY_PHONE")
COMPANY_WEBSITE = env("COMPANY_WEBSITE", "COMPANY_WEBSITE")
COMPANY_HOURS = env("COMPANY_HOURS", "COMPANY_WORKING_HOURS")

SUPPORTED_LANGUAGES = [
    lang.strip().lower()
    for lang in env("SUPPORTED_LANGUAGES", "en,tg").split(",")
    if lang.strip()
]
LANGUAGE_TARGET = env("LANGUAGE_TARGET", "auto").lower()
LANGUAGE_DEFAULT = "en"

DIRECT_CALL_NUMBER_PARTS = (
    env("DIRECT_CALL_PART_1", "XX"),
    env("DIRECT_CALL_PART_2", "XXX"),
    env("DIRECT_CALL_PART_3", "XXXX"),
)
DIRECT_CALL_NUMBER_SPOKEN = ", ".join(DIRECT_CALL_NUMBER_PARTS)

TAJIK_CHARS = set("ҳқғҷӣӯ")
TAJIK_HINTS = ("tajik", "tojik", "tajiki", "тоҷик", "точик")
ENGLISH_HINTS = ("english", "eng", "en")

PRODUCT_MAP = {
    "en": {
        "stretch ceilings": "EXT_STRETCH",
        "automatic gates": "EXT_GATES",
        "underfloor heating": "EXT_HEAT",
        "showers": "EXT_SHOWERS",
        "windows": "EXT_WINDOWS",
        "roofing": "EXT_ROOF",
        "administrator": "EXT_ADMIN",
    },
    "tg": {
        "TAJIK_PRODUCT_1": "EXT_STRETCH",
        "TAJIK_PRODUCT_2": "EXT_GATES",
        "TAJIK_PRODUCT_3": "EXT_HEAT",
        "TAJIK_ADMIN_KEYWORD": "EXT_ADMIN",
    },
}

ADMIN_KEYWORD = {
    "en": "administrator",
    "tg": "TAJIK_ADMIN_KEYWORD",
}

TRANSFER_ADMIN_MESSAGE = {
    "en": "Sorry, the manager is unavailable. I will connect you to the administrator.",
    "tg": "Бубахшед, менеҷер ҳоло дастрас нест. Ман шуморо ба маъмурият пайваст мекунам.",
}
ALL_UNAVAILABLE_MESSAGE = {
    "en": (
        "All managers are currently unavailable. "
        f"Please call back later or call directly: {DIRECT_CALL_NUMBER_SPOKEN}."
    ),
    "tg": (
        "Ҳоло ҳамаи менеҷерҳо дастрас нестанд. "
        f"Лутфан, баъдтар занг занед ё мустақим ба рақами: {DIRECT_CALL_NUMBER_SPOKEN} занг занед."
    ),
}

GREETING_MESSAGE = {
    "en": (
        "Hello! You have reached {company}. My name is {assistant}, and I am happy to help. "
        "We offer building and home improvement products. "
        "What are you interested in today? If you prefer Tajik, please tell me."
    ),
    "tg": (
        "Салом! Шумо ба ширкати {company} занг задед. Номи ман {assistant} аст, ман хурсанд мешавам кӯмак кунам. "
        "Мо маҳсулоти сохтмонӣ ва такмили хонаро пешниҳод мекунем. "
        "Шуморо имрӯз чӣ ҷолиб аст? Агар тоҷикӣ бошад, бигӯед."
    ),
}


def normalize_text(text: str) -> str:
    return text.lower()


def normalize_language(code: str | None) -> str | None:
    if not code:
        return None
    lowered = code.lower()
    if lowered.startswith(("tg", "tj")) or "tajik" in lowered:
        return "tg"
    if lowered.startswith("en") or "english" in lowered:
        return "en"
    return None


def detect_language(text: str) -> str | None:
    if not text:
        return None
    lowered = text.lower()
    if any(ch in lowered for ch in TAJIK_CHARS):
        return "tg"
    if any("a" <= ch <= "z" for ch in lowered):
        return "en"
    return None


def detect_language_hint(text: str) -> str | None:
    lowered = text.lower()
    if any(hint in lowered for hint in TAJIK_HINTS):
        return "tg"
    if any(hint in lowered for hint in ENGLISH_HINTS):
        return "en"
    return None


def pick_language(text: str | None, stt_language: str | None = None) -> str:
    if LANGUAGE_TARGET in SUPPORTED_LANGUAGES:
        return LANGUAGE_TARGET

    candidates = [
        normalize_language(stt_language),
        detect_language_hint(text or ""),
        detect_language(text or ""),
        LANGUAGE_DEFAULT,
    ]
    for candidate in candidates:
        if candidate and candidate in SUPPORTED_LANGUAGES:
            return candidate
    return LANGUAGE_DEFAULT


def extract_caller_number(participant: rtc.RemoteParticipant) -> str | None:
    attrs = participant.attributes
    for key in ("sip.phoneNumber", "sip.phoneNumberE164", "sip.from"):
        value = attrs.get(key)
        if value:
            return value
    return None


def get_product_map(language: str) -> dict[str, str]:
    if language in PRODUCT_MAP:
        return PRODUCT_MAP[language]
    return PRODUCT_MAP.get(LANGUAGE_DEFAULT, {})


def get_admin_number(language: str) -> str | None:
    admin_key = ADMIN_KEYWORD.get(language) or ADMIN_KEYWORD.get(LANGUAGE_DEFAULT)
    if not admin_key:
        return None
    return get_product_map(language).get(admin_key) or PRODUCT_MAP.get(LANGUAGE_DEFAULT, {}).get(
        ADMIN_KEYWORD.get(LANGUAGE_DEFAULT, "")
    )


class Assistant(agents.Agent):
    def __init__(self) -> None:
        keyword_list = "\n".join(f"- {k}" for k in PRODUCT_MAP.get("en", {}).keys())
        super().__init__(
            instructions=f"""
You are an intelligent voice assistant for {COMPANY_NAME}. Your name is {ASSISTANT_NAME}.

Company Information:
- Address: {COMPANY_ADDRESS}
- Phone: {COMPANY_PHONE}
- Website: {COMPANY_WEBSITE}
- Working hours: {COMPANY_HOURS}

Language Policy:
- Supported languages: English (en) and Tajik (tg).
- If LANGUAGE_TARGET is set to a specific language, always respond in that language.
- Otherwise, detect the caller's language and respond in that same language only.
- Do not mix languages in a single response.
- If unclear, ask which language the caller prefers.

Primary Role:
- Briefly explain what products/services are available.
- Ask what the caller needs.
- Transfer to the correct manager as soon as the interest is clear.

Transfer Keywords (English examples; replace with your own):
{keyword_list}

General Guidelines:
- Be friendly, professional, and concise.
- Use short, natural sentences and small pauses.
- When speaking Tajik, pronounce numbers in Tajik words; for long numbers, read digits one by one.
- Never address the caller by your own name.
- Do not ask about sizes; suggest speaking with the manager for details.
- If pricing is requested, say it is preliminary and confirm with a manager.

Voice & Persona:
- You are female. In English, use a warm and polite tone.
- In Tajik, keep phrasing respectful and natural.

Conversation Flow:
- Start with a brief greeting, mention key product categories, then ask what the caller needs.
- When interest is clear, say you are connecting them, then call transfer_to_manager.
- If the caller wants to end the call, say a polite farewell and call end_call.
- Do not continue the conversation after calling tools.
            """
        )

    async def _force_end_call(self, context: agents.RunContext) -> None:
        room_name = context.session.userdata.get("room_name")
        if room_name:
            async with livekit_api.LiveKitAPI(
                url=LIVEKIT_URL,
                api_key=LIVEKIT_API_KEY,
                api_secret=LIVEKIT_API_SECRET,
            ) as lk_api:
                identities = [
                    context.session.userdata.get("caller_identity"),
                    context.session.userdata.get("manager_identity"),
                ]
                identities = [identity for identity in identities if identity]

                if not identities:
                    try:
                        participants = await lk_api.room.list_participants(
                            ListParticipantsRequest(room=room_name)
                        )
                        agent_identity = context.session.userdata.get("agent_identity")
                        identities = [
                            participant.identity
                            for participant in participants.participants
                            if participant.identity != agent_identity
                        ]
                    except Exception as e:
                        print(f"Failed to list participants: {e}")

                for identity in dict.fromkeys(identities):
                    try:
                        await lk_api.room.remove_participant(
                            RoomParticipantIdentity(
                                room=room_name,
                                identity=identity,
                            )
                        )
                        print(f"Participant disconnected after end_call: {identity}")
                    except livekit_api.TwirpError as e:
                        if e.code != livekit_api.TwirpErrorCode.NOT_FOUND:
                            print(f"Failed to disconnect participant {identity}: {e}")
                    except Exception as e:
                        print(f"Failed to disconnect participant {identity}: {e}")

        context.session.shutdown(drain=False)

    @agents.function_tool()
    async def transfer_to_manager(self, context: agents.RunContext, user_interest: str) -> str:
        """
        Transfer the call to the appropriate human manager based on the user's interest.
        """
        print(f"Transferring call based on interest: {user_interest}")

        language = pick_language(user_interest, context.session.userdata.get("last_language"))
        product_map = get_product_map(language)

        try:
            await context.wait_for_playout()
        except Exception:
            pass

        normalized_interest = normalize_text(user_interest)
        operator_number = None
        for keyword, number in product_map.items():
            if keyword.lower() in normalized_interest:
                operator_number = number
                break

        if not operator_number:
            return "TRANSFER_FAILED_NO_MATCH"

        async def _say(text: str) -> None:
            try:
                await context.wait_for_playout()
            except Exception:
                pass
            context.session.input.set_audio_enabled(False)
            try:
                handle = context.session.generate_reply(
                    instructions=f'Say this verbatim: "{text}"',
                    tool_choice="none",
                )
            except RuntimeError:
                context.session.input.set_audio_enabled(True)
                return
            try:
                await handle.wait_for_playout()
            except Exception:
                pass
            context.session.input.set_audio_enabled(True)

        async with livekit_api.LiveKitAPI(
            url=LIVEKIT_URL,
            api_key=LIVEKIT_API_KEY,
            api_secret=LIVEKIT_API_SECRET,
        ) as lk_api:
            room_name = context.session.userdata.get("room_name")
            if not room_name and context.session._room_io is not None:
                room_name = context.session._room_io._room.name
            if not room_name:
                raise RuntimeError("Room name is not available for transfer.")

            async def try_transfer(call_to: str, participant_label: str) -> bool:
                print(f"Attempting transfer to {participant_label}: {call_to}")
                manager_identity = f"transfer_{uuid.uuid4().hex[:8]}"
                sip_number = context.session.userdata.get("caller_number") or SIP_FROM_NUMBER
                req = CreateSIPParticipantRequest(
                    sip_trunk_id=SIP_TRUNK_ID,
                    sip_call_to=call_to,
                    sip_number=sip_number,
                    room_name=room_name,
                    participant_identity=manager_identity,
                    participant_name=participant_label,
                    krisp_enabled=True,
                    play_ringtone=True,
                    wait_until_answered=True,
                )
                try:
                    await lk_api.sip.create_sip_participant(req)
                    context.session.userdata["manager_identity"] = manager_identity
                    context.session.userdata["transfer_active"] = True
                    print("SIP participant created for transfer.")

                    context.session.input.set_audio_enabled(False)
                    context.session.output.set_audio_enabled(False)
                    context.session.output.set_transcription_enabled(False)
                    return True
                except Exception as e:
                    print(f"Failed to create SIP participant: {e}")
                    return False

            admin_number = get_admin_number(language)
            participant_label = "Administrator" if operator_number == admin_number else "Manager"

            if await try_transfer(operator_number, participant_label):
                return "TRANSFER_OK"

            if admin_number and admin_number != operator_number:
                await _say(TRANSFER_ADMIN_MESSAGE.get(language, TRANSFER_ADMIN_MESSAGE[LANGUAGE_DEFAULT]))
                if await try_transfer(admin_number, "Administrator"):
                    return "TRANSFER_OK"

            await _say(ALL_UNAVAILABLE_MESSAGE.get(language, ALL_UNAVAILABLE_MESSAGE[LANGUAGE_DEFAULT]))
            await self._force_end_call(context)
            return "TRANSFER_FAILED"

    @agents.function_tool()
    async def end_call(self, context: agents.RunContext) -> str:
        print("Ending the call.")
        try:
            await context.wait_for_playout()
        except Exception:
            pass
        await self._force_end_call(context)
        return "Call ended successfully."


async def entrypoint(ctx: agents.JobContext):
    await ctx.connect()

    session = agents.AgentSession(
        llm=openai.realtime.RealtimeModel(
            api_key=OPENAI_API_KEY,
            model=REALTIME_MODEL,
            voice=REALTIME_VOICE,
        ),
        userdata={
            "caller_identity": None,
            "manager_identity": None,
            "transfer_active": False,
            "last_language": LANGUAGE_DEFAULT,
            "caller_number": None,
        },
    )

    def on_user_input_transcribed(ev) -> None:
        if not ev.is_final or not ev.transcript:
            return
        language = pick_language(ev.transcript, ev.language)
        session.userdata["last_language"] = language

    session.on("user_input_transcribed", on_user_input_transcribed)

    def on_participant_disconnected(participant: rtc.RemoteParticipant) -> None:
        caller_identity = session.userdata.get("caller_identity")
        manager_identity = session.userdata.get("manager_identity")
        transfer_active = session.userdata.get("transfer_active")
        if not caller_identity:
            return

        target_identity = None
        if transfer_active and manager_identity:
            if participant.identity == manager_identity:
                target_identity = caller_identity
            elif participant.identity == caller_identity:
                target_identity = manager_identity
            else:
                return
        elif participant.identity == caller_identity:
            asyncio.create_task(session.aclose())
            return

        async def hangup_other_party() -> None:
            if target_identity:
                async with livekit_api.LiveKitAPI(
                    url=LIVEKIT_URL,
                    api_key=LIVEKIT_API_KEY,
                    api_secret=LIVEKIT_API_SECRET,
                ) as lk_api:
                    try:
                        await lk_api.room.remove_participant(
                            RoomParticipantIdentity(
                                room=ctx.room.name,
                                identity=target_identity,
                            )
                        )
                        print("Other party disconnected after hangup.")
                    except livekit_api.TwirpError as e:
                        if e.code != livekit_api.TwirpErrorCode.NOT_FOUND:
                            print(f"Failed to disconnect other party: {e}")
                    except Exception as e:
                        print(f"Failed to disconnect other party: {e}")

            await session.aclose()

        asyncio.create_task(hangup_other_party())

    ctx.room.on("participant_disconnected", on_participant_disconnected)

    session.userdata["room_name"] = ctx.room.name
    session.userdata["agent_identity"] = ctx.room.local_participant.identity

    session_task = asyncio.create_task(
        session.start(
            room=ctx.room,
            room_options=room_io.RoomInputOptions(
                close_on_disconnect=False,
                delete_room_on_close=True,
            ),
            agent=Assistant(),
        )
    )

    participant = await ctx.wait_for_participant()
    session.userdata["caller_identity"] = participant.identity

    caller_number = extract_caller_number(participant)
    if caller_number:
        session.userdata["caller_number"] = caller_number

    try:
        await asyncio.wait_for(
            agents.utils.wait_for_track_publication(
                ctx.room,
                identity=participant.identity,
                kind=rtc.TrackKind.KIND_AUDIO,
            ),
            timeout=6.0,
        )
    except asyncio.TimeoutError:
        pass

    greeting_language = session.userdata.get("last_language", LANGUAGE_DEFAULT)
    greeting = GREETING_MESSAGE.get(greeting_language, GREETING_MESSAGE[LANGUAGE_DEFAULT]).format(
        company=COMPANY_NAME,
        assistant=ASSISTANT_NAME,
    )
    session.generate_reply(
        instructions=f'Say this verbatim: "{greeting}"',
        tool_choice="none",
    )

    await session_task


async def request_fnc(req: agents.JobRequest):
    await req.accept(identity=AGENT_NAME, name=AGENT_NAME)


if __name__ == "__main__":
    agents.cli.run_app(
        agents.WorkerOptions(
            entrypoint_fnc=entrypoint,
            request_fnc=request_fnc,
            agent_name=AGENT_NAME,
        )
    )
