import asyncio
import wave

from discord import Member
from discord.ext import voice_recv

from tts_bot.common import AudioManager, settings
from tts_bot.database.model import PageRequest, PageResponse
from tts_bot.database.repository import RecordingRepository
from tts_bot.common.error_handler import NotInVoiceChannelError, BotError

from .record import MultiTrackWavSink


class RecordService:

    def __init__(self, recording_repository : RecordingRepository, audio_manager : AudioManager):
        # server 별 sink
        self.sinks : dict[int, MultiTrackWavSink] = {}
        self.recording_repository = recording_repository
        self.audio_manager = audio_manager

    async def start_recording(self, member:Member):
         

        if member.voice is None or member.voice.channel is None:
            raise NotInVoiceChannelError()

        vc = member.guild.voice_client

        # 봇이 음성 채팅방에 존재하지 않으면
        if vc is None:
            vc = await member.voice.channel.connect(cls=voice_recv.VoiceRecvClient)

        # 녹음 용 클라이언트가 아닌 경우
        if not isinstance(vc, voice_recv.VoiceRecvClient):
            await vc.disconnect(force= False)
            await asyncio.sleep(1.0)
            vc = await member.voice.channel.connect(cls=voice_recv.VoiceRecvClient)

        # 이미 녹음 중이면
        if vc.is_listening():
            raise BotError("이미 녹음 중입니다.")

        # 다른 음성 채널에 존재하면 이동
        if vc.channel != member.voice.channel:
            await vc.move_to(member.voice.channel)

        sink : MultiTrackWavSink = MultiTrackWavSink(target_user_id=member.id)

        self.sinks[member.guild.id] = sink

        vc.listen(sink)

        return True

        

    async def stop_recording(self, member:Member ) -> float | None:

        # 1. 사용자가 음성 채널에 입장하지 않았거나, 서버가 없는 경우
        if member.voice is None or member.voice.channel is None:
            raise NotInVoiceChannelError()

        vc = member.guild.voice_client

        # 2. 봇이 음성 채팅방에 존재하지 않거나, 녹음 전용 클라이언트가 아니거나, 녹음 중이 아닌 경우
        if vc is None or not isinstance(vc, voice_recv.VoiceRecvClient) or not vc.is_listening():
            raise BotError("봇이 녹음 중이 아닙니다.")

        recording_time = await self.get_duration(member=member)

        # 녹음 중 이었다면 
        sink = self.sinks.pop(member.guild.id, None)
        if not sink:
            return None

        # 녹음 종료
        vc.stop_listening()

        return recording_time
    
    async def get_recording_data(self, user_id:int, page_req:PageRequest) -> PageResponse:
        res : PageResponse = await self.recording_repository.get_user_recording_list(user_id=user_id, page_req= page_req)
        return res  

    async def play_recording(self, member:Member, selected_recording:str):
        data_path = str(settings.RECORD_DIR/selected_recording)
        await self.audio_manager.ready_and_playing(member= member, audio=data_path, default_speed= 1.0 )
        
    async def get_duration(self, member:Member) -> float:
        sink :MultiTrackWavSink = self.sinks.get(member.guild.id)

        if sink is None:
            raise BotError("녹음 중인 sink가 존재하지 않습니다.")

        user_record_file: wave.Wave_write  = sink.files.get(str(member.id))

        if not sink or not user_record_file:
            return 0.0

        frames = user_record_file.getnframes()
        return frames / 48000.0  

    async def pause_callback(self, member: Member):
        await self.audio_manager.pause(member)
        
    async def stop_callback(self, member: Member):
        await self.audio_manager.stop(member)

    async def resume_callback(self, member: Member):
        await self.audio_manager.resume(member)