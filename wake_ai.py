import pvporcupine
import pyaudio
import struct

ACCESS_KEY = "OiiAQuDkG0wYj3Nb6X2azS/2QdtDWD9qHv5GpSPNRRhPhligUdI+Xw=="

porcupine = pvporcupine.create(
    access_key=ACCESS_KEY,
    keywords=["jarvis"]  # wake word
)

pa = pyaudio.PyAudio()

audio_stream = pa.open(
    rate=porcupine.sample_rate,
    channels=1,
    format=pyaudio.paInt16,
    input=True,
    frames_per_buffer=porcupine.frame_length
)

def listen_wake():

    while True:

        pcm = audio_stream.read(porcupine.frame_length)

        pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

        result = porcupine.process(pcm)

        if result >= 0:
            return True