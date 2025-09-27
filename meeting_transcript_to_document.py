import os
import whisper
from openai import OpenAI
import google.generativeai as genai
try:
    from moviepy.editor import VideoFileClip
except Exception:
    from moviepy import VideoFileClip
import tempfile
from typing import List, Dict, Any
import json
from dotenv import load_dotenv

# Configure FFmpeg via imageio-ffmpeg if available, so PATH is not required
try:
    import imageio_ffmpeg as _imageio_ffmpeg
    os.environ.setdefault("IMAGEIO_FFMPEG_EXE", _imageio_ffmpeg.get_ffmpeg_exe())
except Exception:
    pass

class SRSGenerator:
    def __init__(self, api_type: str = "openai", api_key: str = None, whisper_model_size: str = "base"):
        """
        Initialize the SRS Generator with OpenAI or Gemini API and Whisper.
        
        Args:
            api_type (str): "openai" or "gemini" - which API to use for SRS generation
            api_key (str): API key for the selected service
            whisper_model_size (str): Whisper model size (base, small, medium, large)
        """
        load_dotenv()
        
        self.api_type = api_type.lower()
        
        # Set API key and initialize client based on type
        if api_key:
            self.api_key = api_key
        elif self.api_type == "openai" and os.getenv("OPENAI_API_KEY"):
            self.api_key = os.getenv("OPENAI_API_KEY")
        elif self.api_type == "gemini" and os.getenv("GEMINI_API_KEY"):
            self.api_key = os.getenv("GEMINI_API_KEY")
        else:
            raise ValueError(f"{self.api_type.upper()} API key is required. Please provide it or set {self.api_type.upper()}_API_KEY environment variable.")
        
        # Initialize API client
        if self.api_type == "openai":
            self.openai_client = OpenAI(api_key=self.api_key)
            self.gemini_client = None
        elif self.api_type == "gemini":
            genai.configure(api_key=self.api_key)
            self.gemini_client = genai.GenerativeModel('gemini-2.0-flash-exp')
            self.openai_client = None
        else:
            raise ValueError("api_type must be either 'openai' or 'gemini'")
        
        # Initialize Whisper model for speech recognition
        print(f"Loading Whisper model: {whisper_model_size}")
        self.whisper_model = whisper.load_model(whisper_model_size)
        print("✅ Whisper model loaded successfully")
        
        # Test API connection
        try:
            if self.api_type == "openai":
                # Test OpenAI API with a simple request
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": "Hello"}],
                    max_tokens=5
                )
                print("✅ OpenAI API connection successful")
            elif self.api_type == "gemini":
                # Test Gemini API with a simple request
                response = self.gemini_client.generate_content("Hello")
                print("✅ Gemini API connection successful")
        except Exception as e:
            raise ValueError(f"{self.api_type.upper()} API connection failed. Please check your API key. Error: {str(e)}")
    
    def extract_audio_from_video(self, video_path: str) -> str:
        """
        Extract audio from video file and save as temporary WAV file.
        
        Args:
            video_path (str): Path to the video file
            
        Returns:
            str: Path to the temporary audio file
        """
        try:
            print(f"Processing video: {video_path}")
            # Load video file
            video = VideoFileClip(video_path)
            
            # Create temporary file for audio
            temp_audio = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_audio_path = temp_audio.name
            temp_audio.close()
            
            # Extract audio and save as WAV
            print("Extracting audio...")
            video.audio.write_audiofile(temp_audio_path, verbose=False, logger=None)
            video.close()
            
            print(f"✅ Audio extracted to: {temp_audio_path}")
            return temp_audio_path
            
        except Exception as e:
            raise Exception(f"Error extracting audio from video: {str(e)}")
    
    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio using Whisper model with multilingual support.
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            Dict: Transcription result with text, language, and segments
        """
        try:
            print("Starting transcription...")
            # Transcribe audio with Whisper
            result = self.whisper_model.transcribe(
                audio_path,
                task="transcribe",
                language=None,  # Auto-detect language
                verbose=False
            )
            
            print(f"✅ Transcription complete. Language: {result.get('language', 'Unknown')}")
            print(f"Text length: {len(result['text'])} characters")
            
            return {
                "text": result["text"],
                "language": result.get("language", "Unknown"),
                "segments": result.get("segments", []),
                "language_probability": result.get("language_probability", 0.0)
            }
            
        except Exception as e:
            raise Exception(f"Error transcribing audio: {str(e)}")
    
    def generate_srs_from_transcript(self, transcript: str, project_name: str = "Project") -> str:
        """
        Generate SRS document from transcript using OpenAI GPT or Gemini.
        
        Args:
            transcript (str): The transcribed text
            project_name (str): Name of the project for the SRS
            
        Returns:
            str: Generated SRS document
        """
        try:
            print(f"Generating SRS document using {self.api_type.upper()}...")
            
            # Create prompt for SRS generation
            prompt = f"""
            You are an expert software requirements analyst. Please analyze the following transcript and generate a comprehensive Software Requirements Specification (SRS) document for the project "{project_name}".

            Transcript:
            {transcript}

            Please create a detailed SRS document with the following structure:

            # Software Requirements Specification
            ## Project: {project_name}

            ### 1. Introduction
            #### 1.1 Purpose
            [Extract and describe the purpose from the transcript]

            #### 1.2 Scope
            [Define what the system will and will not do based on the transcript]

            #### 1.3 Definitions, Acronyms, and Abbreviations
            [List any technical terms mentioned]

            #### 1.4 References
            [Any references mentioned in the transcript]

            #### 1.5 Overview
            [Brief overview of the system]

            ### 2. Overall Description
            #### 2.1 Product Perspective
            [How the system fits into the larger context]

            #### 2.2 Product Functions
            [List of main functions mentioned in the transcript]

            #### 2.3 User Classes and Characteristics
            [Types of users mentioned]

            #### 2.4 Operating Environment
            [Technical environment requirements mentioned]

            #### 2.5 Design and Implementation Constraints
            [Any constraints discussed]

            #### 2.6 User Documentation
            [Documentation requirements mentioned]

            #### 2.7 Assumptions and Dependencies
            [Assumptions made during the discussion]

            ### 3. Specific Requirements
            #### 3.1 Functional Requirements
            [Detailed functional requirements extracted from the transcript]

            #### 3.2 External Interface Requirements
            [User interfaces, hardware interfaces, software interfaces, communications interfaces]

            #### 3.3 Performance Requirements
            [Speed, efficiency, capacity requirements mentioned]

            #### 3.4 Design Constraints
            [Any design limitations discussed]

            #### 3.5 Software System Attributes
            [Reliability, availability, security, maintainability, portability]

            ### 4. Appendices
            #### 4.1 Glossary
            [Technical terms and their definitions]

            #### 4.2 Analysis Models
            [Any diagrams or models mentioned]

            Important Notes:
            - Extract ALL requirements mentioned in the transcript, even if they seem minor
            - If the transcript is short or unclear, make reasonable assumptions based on the context
            - Be thorough and professional in your analysis
            - Format the output as clean markdown
            - If the transcript doesn't contain enough information for a complete SRS, note what additional information is needed
            """
            
            # Generate SRS using selected API
            if self.api_type == "openai":
                response = self.openai_client.chat.completions.create(
                    model="gpt-4",  # Using GPT-4 for better quality
                    messages=[
                        {"role": "system", "content": "You are an expert software requirements analyst with deep knowledge of SRS documentation standards."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=4000,
                    temperature=0.3,  # Lower temperature for more consistent output
                    top_p=0.9
                )
                
                if response and response.choices and response.choices[0].message.content:
                    srs_content = response.choices[0].message.content
                else:
                    raise Exception("No response generated from OpenAI")
                    
            elif self.api_type == "gemini":
                response = self.gemini_client.generate_content(
                    f"You are an expert software requirements analyst with deep knowledge of SRS documentation standards.\n\n{prompt}",
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.3,
                        top_p=0.9,
                        max_output_tokens=4000
                    )
                )
                
                if response and response.text:
                    srs_content = response.text
                else:
                    raise Exception("No response generated from Gemini")
            
            print(f"✅ SRS generated successfully using {self.api_type.upper()}. Length: {len(srs_content)} characters")
            return srs_content
                
        except Exception as e:
            raise Exception(f"Error generating SRS: {str(e)}")
    
    def process_video_to_srs(self, video_path: str, project_name: str = "Project") -> Dict[str, Any]:
        """
        Complete pipeline: video -> audio -> transcript -> SRS.
        
        Args:
            video_path (str): Path to the video file
            project_name (str): Name of the project for the SRS
            
        Returns:
            Dict: Complete results including transcript and SRS
        """
        try:
            print(f"🚀 Starting SRS generation pipeline for project: {project_name}")
            print(f"🤖 Using {self.api_type.upper()} API for SRS generation")
            
            # Step 1: Extract audio from video
            print("📹 Step 1: Extracting audio from video...")
            audio_path = self.extract_audio_from_video(video_path)
            
            # Step 2: Transcribe audio
            print("🎤 Step 2: Transcribing audio...")
            transcription_result = self.transcribe_audio(audio_path)
            
            # Step 3: Generate SRS from transcript
            print("📋 Step 3: Generating SRS document...")
            srs_document = self.generate_srs_from_transcript(
                transcription_result["text"], 
                project_name
            )
            
            # Clean up temporary audio file
            try:
                os.unlink(audio_path)
                print("🧹 Temporary audio file cleaned up")
            except:
                pass
            
            print("🎉 SRS generation pipeline completed successfully!")
            
            return {
                "transcript": transcription_result,
                "srs_document": srs_document,
                "project_name": project_name,
                "video_path": video_path,
                "api_used": self.api_type.upper()
            }
            
        except Exception as e:
            raise Exception(f"Error in video to SRS pipeline: {str(e)}")
    
    def save_srs_to_file(self, srs_content: str, output_path: str):
        """
        Save SRS document to a file.
        
        Args:
            srs_content (str): The SRS document content
            output_path (str): Path where to save the SRS file
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(srs_content)
            print(f"✅ SRS document saved to: {output_path}")
        except Exception as e:
            raise Exception(f"Error saving SRS file: {str(e)}")
