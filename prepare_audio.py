import pathlib,re,subprocess,imageio_ffmpeg
src=next(pathlib.Path('app/src/main/java').rglob('MainActivity.java')).read_text()
rows=re.findall(r'\{"([^"]+)","([^"]+)","([^"]*)","([^"]*)","([^"]*)","([^"]*)"\}',src)
out=pathlib.Path('app/src/main/assets/media');out.mkdir(parents=True,exist_ok=True)
assert rows, 'No descriptions found'
for i,(name,cat,desc,*_) in enumerate(rows):
 wav=out/f'{i}.wav'
 title=out/f'{i}-title.wav'
 subprocess.run(['piper','--model','ca_ES-upc_ona-medium.onnx','--output_file',str(title)],input=name,text=True,check=True)
 subprocess.run(['piper','--model','it_IT-paola-medium.onnx','--output_file',str(wav)],input=desc,text=True,check=True)
 subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-i',str(title),'-i',str(wav),'-filter_complex','[0:a]aresample=22050[a];[1:a]aresample=22050[b];[a][b]concat=n=2:v=0:a=1','-codec:a','libmp3lame','-b:a','64k',str(out/f'{i}.mp3')],check=True)
 wav.unlink();title.unlink()
print('MP3 generated:',len(list(out.glob('*.mp3'))))
