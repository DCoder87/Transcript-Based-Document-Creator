#!/usr/bin/env python3
"""
Command Line Interface for SRS Generator
"""

import argparse
import os
import sys
from srs_generator import SRSGenerator
from dotenv import load_dotenv

def main():
    parser = argparse.ArgumentParser(
        description="Generate SRS documents from video files using AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py video.mp4 --project "My Project"
  python cli.py meeting.avi --output srs_document.md
  python cli.py audio.wav --api-key YOUR_API_KEY
        """
    )
    
    parser.add_argument(
        "input_file",
        help="Path to the video or audio file"
    )
    
    parser.add_argument(
        "--project", "-p",
        default="Project",
        help="Project name for the SRS document (default: Project)"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output file path for the SRS document (default: auto-generated)"
    )
    
    parser.add_argument(
        "--api-key", "-k",
        help="Gemini API key (can also be set via GEMINI_API_KEY environment variable)"
    )
    
    parser.add_argument(
        "--transcript-only", "-t",
        action="store_true",
        help="Only generate transcript, skip SRS generation"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    parser.add_argument(
        "--whisper-model",
        choices=["tiny", "base", "small", "medium", "large"],
        default="base",
        help="Whisper model size (default: base)"
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Validate input file
    if not os.path.exists(args.input_file):
        print(f"❌ Error: Input file '{args.input_file}' does not exist")
        sys.exit(1)
    
    # Get API key
    api_key = args.api_key or os.getenv("GEMINI_API_KEY")
    if not api_key and not args.transcript_only:
        print("❌ Error: Gemini API key is required. Set GEMINI_API_KEY environment variable or use --api-key")
        sys.exit(1)
    
    try:
        # Initialize SRS Generator
        if args.verbose:
            print("🔄 Initializing SRS Generator...")
        
        generator = SRSGenerator(gemini_api_key=api_key)
        
        # Process the file
        if args.verbose:
            print(f"🔄 Processing file: {args.input_file}")
            print(f"🔄 Project name: {args.project}")
        
        if args.transcript_only:
            # Only generate transcript
            print("🎤 Extracting audio from video...")
            audio_path = generator.extract_audio_from_video(args.input_file)
            
            print("🎤 Transcribing audio...")
            transcript_result = generator.transcribe_audio(audio_path)
            
            # Clean up
            try:
                os.unlink(audio_path)
            except:
                pass
            
            # Display transcript
            print("\n" + "="*50)
            print("📝 TRANSCRIPT")
            print("="*50)
            print(f"Language: {transcript_result['language']}")
            print(f"Language Probability: {transcript_result.get('language_probability', 0):.2%}")
            print(f"Text Length: {len(transcript_result['text'])} characters")
            print(f"Segments: {len(transcript_result['segments'])}")
            print("\n" + "-"*50)
            print("TRANSCRIPT TEXT:")
            print("-"*50)
            print(transcript_result['text'])
            
            # Save transcript to file
            transcript_filename = f"transcript_{args.project}_{os.path.splitext(os.path.basename(args.input_file))[0]}.txt"
            with open(transcript_filename, 'w', encoding='utf-8') as f:
                f.write(f"Project: {args.project}\n")
                f.write(f"Source File: {args.input_file}\n")
                f.write(f"Language: {transcript_result['language']}\n")
                f.write(f"Language Probability: {transcript_result.get('language_probability', 0):.2%}\n")
                f.write(f"Text Length: {len(transcript_result['text'])} characters\n")
                f.write(f"Segments: {len(transcript_result['segments'])}\n")
                f.write("\n" + "="*50 + "\n")
                f.write("TRANSCRIPT TEXT:\n")
                f.write("="*50 + "\n")
                f.write(transcript_result['text'])
            
            print(f"\n✅ Transcript saved to: {transcript_filename}")
            
        else:
            # Generate full SRS
            result = generator.process_video_to_srs(args.input_file, args.project)
            
            # Determine output filename
            if args.output:
                output_filename = args.output
            else:
                base_name = os.path.splitext(os.path.basename(args.input_file))[0]
                output_filename = f"SRS_{args.project}_{base_name}.md"
            
            # Save SRS document
            generator.save_srs_to_file(result["srs_document"], output_filename)
            
            # Display summary
            print("\n" + "="*50)
            print("📋 SRS GENERATION COMPLETE")
            print("="*50)
            print(f"Project: {result['project_name']}")
            print(f"Input File: {result['video_path']}")
            print(f"Output File: {output_filename}")
            print(f"Language: {result['transcript']['language']}")
            print(f"Transcript Length: {len(result['transcript']['text'])} characters")
            print(f"SRS Length: {len(result['srs_document'])} characters")
            
            # Save transcript as well
            transcript_filename = f"transcript_{args.project}_{os.path.splitext(os.path.basename(args.input_file))[0]}.txt"
            with open(transcript_filename, 'w', encoding='utf-8') as f:
                f.write(result['transcript']['text'])
            print(f"Transcript saved to: {transcript_filename}")
            
            print("\n✅ SRS generation completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
