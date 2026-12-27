import sherpa_onnx,soundfile as sf,sys
from concurrent.futures import ThreadPoolExecutor
a,sr=sf.read('work/a16.wav',dtype='float32')
m='models/sherpa-onnx-whisper-small/small-'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m+'encoder.int8.onnx',decoder=m+'decoder.int8.onnx',tokens=m+'tokens.txt',num_threads=4)
for t in range(0,60,20):
    s=r.create_stream(); s.accept_waveform(sr,a[t*sr:(t+22)*sr]); r.decode_stream(s)
    print(t,s.result.lang,s.result.text,flush=True)
