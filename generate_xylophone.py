import numpy as np
import wave
import struct
import os

def create_note(frequency, duration, sample_rate=44100, amplitude=0.5):
    """
    Creates a single note with a xylophone-like sharp attack and fast decay.
    """
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    
    # Fundamental frequency (Sine wave)
    wave_data = np.sin(2 * np.pi * frequency * t)
    
    # Add harmonics for a "woody" timbre
    wave_data += 0.3 * np.sin(2 * np.pi * (2.1 * frequency) * t)  # Slight inharmonicity
    wave_data += 0.1 * np.sin(2 * np.pi * (3.0 * frequency) * t)
    
    # Amplitude Envelope: Sharp Attack, Exponential Decay
    attack_time = 0.005
    decay_time = duration - attack_time
    
    attack_samples = int(attack_time * sample_rate)
    decay_samples = len(t) - attack_samples
    
    # Linear attack
    envelope_attack = np.linspace(0, 1, attack_samples)
    # Exponential decay
    envelope_decay = np.exp(-5 * np.linspace(0, 1, decay_samples))
    
    envelope = np.concatenate([envelope_attack, envelope_decay])
    
    return wave_data * envelope * amplitude

def generate_xylophone_rhythm(output_path):
    sample_rate = 44100
    
    # Define notes (C6, E6, G6)
    notes = [1046.50, 1318.51, 1567.98] # C6, E6, G6
    note_duration = 0.15
    gap_duration = 0.05
    
    full_audio = np.array([], dtype=np.float32)
    
    # Create the rhythm: 3 crisp notes
    for freq in notes:
        note_audio = create_note(freq, note_duration, sample_rate)
        gap_audio = np.zeros(int(gap_duration * sample_rate))
        full_audio = np.concatenate([full_audio, note_audio, gap_audio])
    
    # Normalize and convert to 16-bit PCM
    full_audio = (full_audio * 32767).astype(np.int16)
    
    with wave.open(output_path, 'w') as wav_file:
        wav_file.setnchannels(1) # Mono
        wav_file.setsampwidth(2) # 2 bytes per sample
        wav_file.setframerate(sample_rate)
        
        for sample in full_audio:
            wav_file.writeframes(struct.pack('<h', sample))

if __name__ == "__main__":
    output_filename = "xylophone_rhythm.wav"
    print(f"Generating {output_filename}...")
    generate_xylophone_rhythm(output_filename)
    print("Done!")
