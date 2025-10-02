"""
Speech-to-Text module for Ad-Compliance Scanner
Handles audio transcription using Whisper API (placeholder implementation)
"""

import os
import logging
from typing import Dict, List
import tempfile

logger = logging.getLogger(__name__)

class STTProcessor:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')  # For Whisper API
        self.whisper_model = os.getenv('WHISPER_MODEL', 'whisper-1')
        if not self.api_key:
            logger.warning("OpenAI API key not found. Using placeholder implementation.")
    
    def transcribe_audio(self, audio_path: str) -> Dict[str, any]:
        """
        Transcribe audio file to text
        Returns: {
            'text': transcribed text,
            'confidence': confidence score,
            'segments': detailed segments with timestamps,
            'language': detected language
        }
        """
        try:
            if self.api_key:
                return self._transcribe_with_whisper(audio_path)
            else:
                return self._transcribe_placeholder(audio_path)
        except Exception as e:
            logger.error(f"Error transcribing audio {audio_path}: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'segments': [],
                'language': 'unknown',
                'error': str(e)
            }
    
    def _transcribe_with_whisper(self, audio_path: str) -> Dict[str, any]:
        """
        Transcribe using OpenAI Whisper API
        """
        try:
            # Placeholder for OpenAI Whisper API implementation
            # import openai
            # openai.api_key = self.api_key
            
            # with open(audio_path, 'rb') as audio_file:
            #     transcript = openai.Audio.transcribe(
            #         model=self.whisper_model,
            #         file=audio_file,
            #         response_format="verbose_json",
            #         timestamp_granularities=["segment"]
            #     )
            
            # return {
            #     'text': transcript.text,
            #     'confidence': transcript.words[0].confidence if transcript.words else 0.0,
            #     'segments': [
            #         {
            #             'start': seg.start,
            #             'end': seg.end,
            #             'text': seg.text,
            #             'confidence': seg.words[0].confidence if seg.words else 0.0
            #         }
            #         for seg in transcript.segments
            #     ],
            #     'language': transcript.language
            # }
            
            # For now, return placeholder data
            return {
                'text': f"PLACEHOLDER STT: Audio transcription from {os.path.basename(audio_path)}",
                'confidence': 0.87,
                'segments': [
                    {
                        'start': 0.0,
                        'end': 5.0,
                        'text': f"Sample spoken claim from {os.path.basename(audio_path)}",
                        'confidence': 0.87
                    }
                ],
                'language': 'en'
            }
        except Exception as e:
            logger.error(f"Whisper API error: {e}")
            return self._transcribe_placeholder(audio_path)
    
    def _transcribe_placeholder(self, audio_path: str) -> Dict[str, any]:
        """
        Placeholder implementation when API is not available
        """
        try:
            # Basic file validation
            file_size = os.path.getsize(audio_path)
            file_ext = os.path.splitext(audio_path)[1].lower()
            
            return {
                'text': f"Placeholder STT: Audio file {os.path.basename(audio_path)} ({file_size} bytes, {file_ext})",
                'confidence': 0.6,
                'segments': [
                    {
                        'start': 0.0,
                        'end': 3.0,
                        'text': f"Sample health claim from {os.path.basename(audio_path)}",
                        'confidence': 0.6
                    }
                ],
                'language': 'en',
                'note': 'This is placeholder STT data. Configure OpenAI API for real speech transcription.'
            }
        except Exception as e:
            logger.error(f"Placeholder STT error: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'segments': [],
                'language': 'unknown',
                'error': str(e)
            }
    
    def extract_audio_from_video(self, video_path: str) -> str:
        """
        Extract audio from video file for transcription
        Returns path to extracted audio file
        """
        try:
            import subprocess
            
            # Create temporary audio file
            temp_audio = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_audio_path = temp_audio.name
            temp_audio.close()
            
            # Extract audio using ffmpeg
            cmd = [
                'ffmpeg', '-i', video_path, 
                '-vn',  # No video
                '-acodec', 'pcm_s16le',  # Audio codec
                '-ar', '16000',  # Sample rate
                '-ac', '1',  # Mono
                '-y',  # Overwrite output file
                temp_audio_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"FFmpeg error: {result.stderr}")
                return None
            
            return temp_audio_path
            
        except Exception as e:
            logger.error(f"Error extracting audio from video: {e}")
            return None
    
    def transcribe_video(self, video_path: str) -> Dict[str, any]:
        """
        Transcribe audio from video file
        """
        try:
            # Extract audio first
            audio_path = self.extract_audio_from_video(video_path)
            if not audio_path:
                return {
                    'text': '',
                    'confidence': 0.0,
                    'segments': [],
                    'language': 'unknown',
                    'error': 'Failed to extract audio from video'
                }
            
            # Transcribe audio
            result = self.transcribe_audio(audio_path)
            
            # Clean up temporary audio file
            try:
                os.unlink(audio_path)
            except:
                pass
            
            return result
            
        except Exception as e:
            logger.error(f"Error transcribing video: {e}")
            return {
                'text': '',
                'confidence': 0.0,
                'segments': [],
                'language': 'unknown',
                'error': str(e)
            }
    
    def combine_transcriptions(self, transcriptions: List[Dict[str, any]]) -> str:
        """
        Combine multiple transcriptions into a single text string
        """
        combined_text = []
        for transcription in transcriptions:
            if isinstance(transcription, dict) and 'text' in transcription:
                text = transcription['text'].strip()
                if text:
                    combined_text.append(text)
            elif isinstance(transcription, str):
                combined_text.append(transcription.strip())
        
        return '\n'.join(combined_text)

# Initialize STT processor
stt_processor = STTProcessor()
