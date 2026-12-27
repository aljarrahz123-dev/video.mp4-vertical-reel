# lifts the voice off the music bed (UVR MDX vocal model) -> work/voc.wav (44.1k stereo), work/bed.wav, work/v16.wav
import sherpa_onnx as s,soundfile as sf,numpy as np,subprocess
C=s.OfflineSourceSeparationConfig(model=s.OfflineSourceSeparationModelConfig(uvr=s.OfflineSourceSeparationUvrModelConfig(model='models/UVR-MDX-NET-Voc_FT.onnx'),num_threads=4))
a,sr=sf.read('work/a44.wav',dtype='float32');o=s.OfflineSourceSeparation(C).process(sample_rate=sr,samples=np.ascontiguousarray(a.T))
for n,x in zip(('voc','bed'),o.stems):sf.write(f'work/{n}.wav',np.array(x.data).T,o.sample_rate)
subprocess.run('ffmpeg -v error -y -i work/voc.wav -ac 1 -ar 16000 work/v16.wav',shell=True,check=True)
