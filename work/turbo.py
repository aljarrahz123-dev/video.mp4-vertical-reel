import sherpa_onnx,soundfile as sf
a,sr=sf.read('work/a16.wav',dtype='float32')
m='models/sherpa-onnx-whisper-turbo/turbo-'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m+'encoder.int8.onnx',decoder=m+'decoder.int8.onnx',tokens=m+'tokens.txt',num_threads=2,language='ar')
for s0,e in((0,18.95),(18.8,37.5),(37,59.2)):
    s=r.create_stream(); s.accept_waveform(sr,a[int(s0*sr):int(e*sr)]); r.decode_stream(s); print(s0,s.result.text,flush=True)
