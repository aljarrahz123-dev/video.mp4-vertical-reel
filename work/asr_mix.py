import sherpa_onnx,soundfile as sf
m='models/sherpa-onnx-whisper-turbo/turbo-'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m+'encoder.int8.onnx',decoder=m+'decoder.int8.onnx',tokens=m+'tokens.txt',num_threads=2,language='ar')
a,sr=sf.read('work/mix16.wav',dtype='float32')
for x,y in((0,6.15),(0,15.9),(15.95,28.75),(28.7,40)):
    s=r.create_stream();s.accept_waveform(sr,a[int(x*sr):int(y*sr)]);r.decode_stream(s);print(s.result.text)
