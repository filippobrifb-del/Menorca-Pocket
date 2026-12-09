import pathlib,re,requests,html,os
from PIL import Image
from io import BytesIO
from xml.sax.saxutils import escape
src=next(pathlib.Path('app/src/main/java').rglob('MainActivity.java')).read_text()
rows=re.findall(r'\{"([^"]+)","([^"]+)","([^"]*)","([^"]*)","([^"]*)","([^"]*)"\}',src)
out=pathlib.Path('app/src/main/assets/media');out.mkdir(parents=True,exist_ok=True)
s=requests.Session();s.headers['User-Agent']='MenorcaPocket/0.5 (https://github.com/filippobrifb-del/Menorca-Pocket)'
for i,(name,cat,desc,*_) in enumerate(rows):
 try:
  query={'Es Castell':'Es Castell Cales Fonts','Cala Mitjana':'Cala Mitjana Menorca beach'}.get(name,name+' Menorca')
  data=s.get('https://commons.wikimedia.org/w/api.php',params={'action':'query','format':'json','generator':'search','gsrnamespace':6,'gsrsearch':query+' filetype:bitmap','gsrlimit':35,'prop':'imageinfo','iiprop':'url|extmetadata','iiurlwidth':960},timeout=15).json()
  for page in sorted(data.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',99)):
   if name.lower().replace("’","'") not in page['title'].lower().replace("’","'") and not (name=='Es Castell' and 'cales fonts' in page['title'].lower()):continue
   info=page['imageinfo'][0];m=info['extmetadata'];lic=m.get('LicenseShortName',{}).get('value','');author=html.unescape(re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')))
   if not author or not (lic.startswith('CC BY') or lic in ('CC0','Public domain')):continue
   im=Image.open(BytesIO(s.get(info.get('thumburl',info['url']),timeout=20).content)).convert('RGB');im.thumbnail((960,960))
   if im.width<480:continue
   im.save(out/f'{i}.jpg',quality=86)
   (out/f'{i}.txt').write_text(author+' | '+lic+' | '+info['descriptionurl']+' | '+m.get('LicenseUrl',{}).get('value','')+' | Ridimensionata')
   break
 except Exception as e: print('Photo unavailable',name,e)
 if os.environ.get('SPEECH_KEY') and os.environ.get('SPEECH_REGION'):
  try:
   ssml='<speak version="1.0" xml:lang="it-IT"><voice name="it-IT-ElsaNeural"><prosody rate="-8%">'+escape(name+'. '+desc)+'</prosody></voice></speak>'
   a=s.post('https://'+os.environ['SPEECH_REGION']+'.tts.speech.microsoft.com/cognitiveservices/v1',headers={'Ocp-Apim-Subscription-Key':os.environ['SPEECH_KEY'],'Content-Type':'application/ssml+xml','X-Microsoft-OutputFormat':'audio-24khz-48kbitrate-mono-mp3'},data=ssml.encode(),timeout=30);a.raise_for_status();(out/f'{i}.mp3').write_bytes(a.content)
  except Exception as e: print('Audio unavailable',name,type(e).__name__)
print('Photos:',len(list(out.glob('*.jpg'))),'MP3:',len(list(out.glob('*.mp3'))))
