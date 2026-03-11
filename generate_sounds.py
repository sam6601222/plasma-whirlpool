import numpy as np
import wave
import struct
import os

def create_xylophone_note(frequency, duration, sample_rate=44100, amplitude=0.5):
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    wave_data = np.sin(2 * np.pi * frequency * t)
    wave_data += 0.3 * np.sin(2 * np.pi * (2.1 * frequency) * t)
    wave_data += 0.1 * np.sin(2 * np.pi * (3.0 * frequency) * t)
    
    attack_time = 0.005
    decay_samples = len(t) - int(attack_time * sample_rate)
    envelope = np.concatenate([np.linspace(0, 1, int(attack_time * sample_rate)), 
                               np.exp(-7 * np.linspace(0, 1, decay_samples))])
    return wave_data * envelope[:len(t)] * amplitude

def create_piano_note(frequency, duration, sample_rate=44100, amplitude=0.4):
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    # Fundamental + rich harmonics
    wave_data = np.sin(2 * np.pi * frequency * t)
    wave_data += 0.5 * np.sin(2 * np.pi * 2 * frequency * t)
    wave_data += 0.25 * np.sin(2 * np.pi * 3 * frequency * t)
    wave_data += 0.12 * np.sin(2 * np.pi * 4 * frequency * t)
    
    # Piano envelope: slightly slower attack than xylophone, longer decay
    attack_time = 0.02
    decay_samples = len(t) - int(attack_time * sample_rate)
    envelope = np.concatenate([np.linspace(0, 1, int(attack_time * sample_rate)), 
                               np.exp(-3 * np.linspace(0, 1, decay_samples))])
    return wave_data * envelope[:len(t)] * amplitude

def save_wav(output_path, audio_data, sample_rate=44100):
    audio_data = (audio_data * 32767).astype(np.int16)
    with wave.open(output_path, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_data.tobytes())

def generate_5s_rhythm(instrument_type, output_path):
    sample_rate = 44100
    total_duration = 5.0
    bpm = 120
    beat_duration = 60.0 / bpm
    
    # Frequencies (C5 to C6 range)
    c5, e5, g5, a5, c6 = 523.25, 659.25, 783.99, 880.00, 1046.50
    melody = [c5, e5, g5, a5, c6, a5, g5, e5] * 2
    
    full_audio = np.zeros(int(sample_rate * total_duration))
    
    for i, freq in enumerate(melody):
        start_sample = int(i * beat_duration * 0.5 * sample_rate)
        if start_sample >= len(full_audio): break
        
        note_dur = beat_duration * 0.4
        if instrument_type == 'xylophone':
            note_audio = create_xylophone_note(freq, note_dur, sample_rate)
        else:
            note_audio = create_piano_note(freq, note_dur, sample_rate)
            
        end_sample = min(start_sample + len(note_audio), len(full_audio))
        full_audio[start_sample:end_sample] += note_audio[:end_sample-start_sample]

    # Global normalization
    if np.max(np.abs(full_audio)) > 0:
        full_audio = full_audio / np.max(np.abs(full_audio)) * 0.8
        
    save_wav(output_path, full_audio, sample_rate)

if __name__ == "__main__":
    print("Generating 5s Xylophone...")
    generate_5s_rhythm('xylophone', 'xylophone_5s.wav')
    print("Generating 5s Piano...")
    generate_5s_rhythm('piano', 'piano_5s.wav')
    print("Done!")
