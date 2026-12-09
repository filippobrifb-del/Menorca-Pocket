import pathlib,re,subprocess
src=next(pathlib.Path('app/src/main/java').rglob('MainActivity.java')).read_text()
rows=re.findall(r'\{"([^"]+)","([^"]+)","([^"]*)","([^"]*)","([^"]*)","([^"]*)"\}',src)
out=pathlib.Path('app/src/main/assets/media');out.mkdir(parents=True,exist_ok=True)
assert rows, 'No descriptions found'
for i,(name,cat,desc,*_) in enumerate(rows[:9]):
 wav=out/f'{i}.wav'
 subprocess.run(['piper','--model','it_IT-paola-medium.onnx','--output_file',str(wav)],input=name+'. '+desc,text=True,check=True)
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(wav),'-codec:a','libmp3lame','-b:a','64k',str(out/f'{i}.mp3')],check=True)
 wav.unlink()
print('MP3 generated:',len(list(out.glob('*.mp3'))))
