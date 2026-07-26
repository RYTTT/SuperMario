import wave
import struct
import math
import os

def generate_square_wave(frequency, duration, sample_rate=44100, volume=0.2):
    frames = int(sample_rate * duration)
    wave_data = []
    for i in range(frames):
        t = float(i) / sample_rate
        # Square wave
        val = 1 if math.sin(2 * math.pi * frequency * t) > 0 else -1
        # Apply simple envelope
        env = 1.0
        if i < 1000:
            env = i / 1000
        elif i > frames - 1000:
            env = (frames - i) / 1000
        sample = val * volume * env * 32767
        wave_data.append(int(sample))
    return wave_data

def save_wav(filename, data, sample_rate=44100):
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        for sample in data:
            f.writeframesraw(struct.pack('<h', sample))

def create_bgm():
    # Simple repeating melody
    notes = [
        (261.63, 0.2), # C4
        (329.63, 0.2), # E4
        (392.00, 0.2), # G4
        (523.25, 0.4), # C5
        (392.00, 0.2), # G4
        (329.63, 0.2), # E4
        
        (293.66, 0.2), # D4
        (349.23, 0.2), # F4
        (440.00, 0.2), # A4
        (587.33, 0.4), # D5
        (440.00, 0.2), # A4
        (349.23, 0.2), # F4
    ]
    
    full_data = []
    # loop melody 4 times to make it longer
    for _ in range(4):
        for freq, duration in notes:
            full_data.extend(generate_square_wave(freq, duration))
            
    os.makedirs('assets', exist_ok=True)
    save_wav('assets/bgm.wav', full_data)

if __name__ == '__main__':
    create_bgm()
    print("BGM generated successfully!")
