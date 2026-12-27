import sherpa_onnx,soundfile as sf,sys
a,sr=sf.read('work/a16.wav',dtype='float32')
m='models/sherpa-onnx-whisper-small/small-';L=sys.argv[1]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m+'encoder.int8.onnx',decoder=m+'decoder.int8.onnx',tokens=m+'tokens.txt',num_threads=2,language=L)
for t in (0,20,40):
    s=r.create_stream(); s.accept_waveform(sr,a[t*sr:(t+21)*sr]); r.decode_stream(s); print(L,t,s.result.text,flush=True)
