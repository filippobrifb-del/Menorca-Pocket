import pathlib,re,requests,html,os,unicodedata
from PIL import Image
from io import BytesIO
from xml.sax.saxutils import escape
src=next(pathlib.Path('app/src/main/java').rglob('MainActivity.java')).read_text()
rows=re.findall(r'\{"([^"]+)","([^"]+)","([^"]*)","([^"]*)","([^"]*)","([^"]*)"\}',src)
out=pathlib.Path('app/src/main/assets/media');out.mkdir(parents=True,exist_ok=True)
s=requests.Session();s.headers['User-Agent']='MenorcaPocket/0.5 (https://github.com/filippobrifb-del/Menorca-Pocket)'
def norm(v):
 return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',v.lower()).encode('ascii','ignore').decode()).strip()
aliases={
 'Maó':['Mahon','Mao'], 'Es Castell':['Cales Fonts','Villacarlos'], 'Monte Toro':['El Toro','Mont Toro'],
 'Binibèquer Vell':['Binibeca Vell','Binibeca Viejo'], 'Binibèquer Nou':['Binibeca Nou','Playa de Binibeca'],
 'Binissafúller':['Binisafuller','Binisafua'], 'Binissafullet':['Binisafullet'],
 'Talayot de Trebalúger':['Talaiot de Trebaluger','Talayot de Trebaluger'],
 'Navetas de Rafal Rubí':['Navetes de Rafal Rubi','Navetas de Rafal Rubi'],
 'Far de Sant Carles':['Faro de San Carlos','Far de Sant Carles'],
 'Far de l’Illa de l’Aire':['Faro de Isla del Aire'],
 "Far de l'Illa de l'Aire":['Faro de Isla del Aire','Illa de l Aire lighthouse'],
 'Far de Favàritx':['Faro de Favaritx'], 'Far de Cavalleria':['Faro de Cavalleria'],
 'Far de Punta Nati':['Faro de Punta Nati'], "Far d'Artrutx":['Faro de Artrutx'],
 'Sa Farola':['Faro de Ciutadella'], 'Cala Presili':['Capifort','Cala Presili'],
 'Cala Tortuga':['Arenal de Morella','Cala Tortuga'], 'Algaiarens':['La Vall Menorca','Algaiarens'],
 'Torelló':['Talaiot de Torello','Talayot de Torello'], 'Binicodrell de Darrera':['Binicodrell'],
 'Sa Torreta de Tramuntana':['Torreta de Tramuntana'], 'Son Mercer de Baix':['Cova des Moro','Son Mercer de Baix'],
 'Necròpolis de Cala Morell':['Necropolis de Cala Morell'], 'Cornia Nou':['Cornia Nou','Cornia Nou talaiot'],
 'Santandria':['Cala Santandria'], 'Son Parc':['Son Saura del Nord','Arenal de Son Saura'],
 'Na Macaret':['Na Macaret','Macaret'], 'Es Caló Blanc':['Calo Blanc Menorca'],
 'Cala en Turqueta':['Cala Turqueta'], 'Macarelleta':['Cala Macarelleta']
}
preferred={"Son Bou":["Son Bou beach","Platja de Son Bou"],"Cala Pregonda":["Cala Pregonda aerial","Cala Pregonda vista aérea"],"Naveta des Tudons":["Naveta des Tudons","Naveta d Es Tudons"],"Maó":["Port de Maó night","Mahon harbour night"],"Sant Lluís":["Sant Lluis town","Sant Lluis church"],"Ferreries":["Ferreries town","Ferreries carrer"],"Es Mercadal":["Es Mercadal town","Es Mercadal village"],"Macarelleta":["Cala Macarelleta beach"],"Cala Fustam":["Cala Fustam","Cala Fustam beach"],"Binigaus":["Platja de Binigaus","Binigaus beach"],"Biniparratx":["Cala Biniparratx","Biniparratx beach"],"Binibèquer Nou":["Playa de Binibeca","Platja de Binibèquer"],"Alcaufar":["Cala Alcaufar","Alcaufar beach"],"Son Saura":["Son Saura beach Ciutadella","Platja de Son Saura sud"],"Cala Blanca":["Cala Blanca beach Menorca"],"Son Xoriguer":["Son Xoriguer beach","Platja de Son Xoriguer"],"Cavalleria":["Platja de Cavalleria","Cavalleria beach"],"Algaiarens":["Platja Algaiarens","La Vall beach Menorca"],"Cala Morell":["Cala Morell bay","Cala Morell beach"],"Navetas de Rafal Rubí":["Navetes de Rafal Rubi","Rafal Rubi naveta"],"Necròpolis de Cala Morell":["Necropolis de Cala Morell","Cala Morell necropolis"],"Far de Punta Nati":["Faro de Punta Nati","Punta Nati lighthouse"],"Far de l'Illa de l'Aire":["Punta Prima Illa de l Aire lighthouse","Punta Prima Faro Isla del Aire"],"Far de Sant Carles":["Faro de San Carlos Menorca","Far de Sant Carles"]}
for i,(name,cat,desc,*_) in enumerate(rows):
 try:
  terms=[name]+aliases.get(name,[])
  queries=([ 'Es Castell Cales Fonts' ] if name=='Es Castell' else ['Cala Mitjana Menorca beach'] if name=='Cala Mitjana' else [])+[t+' Menorca' for t in terms]
  if name in preferred: queries=[q+' Menorca' for q in preferred[name]]+[t for t in terms]+[t+' Menorca' for t in terms]
  if name=='Cala Llonga': queries=['Cala Llonga Maó Menorca','Cala Llonga Mahon']
  if name=='Son Xoriguer': queries=['Platja Son Xoriguer','Playa Son Xoriguer','Son Xoriguer Menorca']
  for query in queries:
   data=s.get('https://commons.wikimedia.org/w/api.php',params={'action':'query','format':'json','generator':'search','gsrnamespace':6,'gsrsearch':query+' filetype:bitmap','gsrlimit':50,'prop':'imageinfo','iiprop':'url|extmetadata','iiurlwidth':960},timeout=20).json()
   for page in sorted(data.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',99)):
    try:
     title=norm(page['title'])
     if re.search(r'\b(map|maps|mapa|cartina|karte|locator|flag|escudo|coat of arms|plan)\b',title):continue
     if cat=='Spiagge' and re.search(r'\b(far|faro|lighthouse|phare|necropolis|naveta)\b',title):continue
     if name=='Cala Morell' and 'necropolis' in title:continue
     if name=='Cala Llonga' and re.search(r'\b(mallorca|cala d or|ibiza|eivissa)\b',title):continue
     if name=='Son Xoriguer' and not re.search(r'\b(platja|playa|beach|plage|strand)\b',title):continue
     if name=='Llucmaçanes' and 'gegants' in title:continue
     if name=='Son Saura' and re.search(r'\b(nord|north|son parc)\b',title):continue
     if name=='Maó' and not re.search(r'\b(night|noche|nit|nocturn\w*)\b',title):continue
     if name=='Cala Pregonda' and not re.search(r'\b(aerial|aerea|aeri|drone|air)\b',title):continue
     if not any(norm(t) in title for t in terms) and not any(norm(t) in title for t in preferred.get(name,[])):continue
     info=page['imageinfo'][0];m=info['extmetadata'];lic=m.get('LicenseShortName',{}).get('value','');author=html.unescape(re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')))
     if not author or not (lic.startswith('CC BY') or lic in ('CC0','Public domain')):continue
     resp=s.get(info.get('thumburl',info['url']),timeout=25);resp.raise_for_status()
     im=Image.open(BytesIO(resp.content)).convert('RGB');im.thumbnail((960,960))
     if min(im.size)<320:continue
     im.save(out/f'{i}.jpg',quality=86)
     (out/f'{i}.txt').write_text(author+' | '+lic+' | '+info['descriptionurl']+' | '+m.get('LicenseUrl',{}).get('value','')+' | Ridimensionata')
     print('PHOTO',i,name,page['title'],flush=True)
     break
    except Exception as e: print('Candidate unavailable',name,type(e).__name__)
   if (out/f'{i}.jpg').exists():break
  if not (out/f'{i}.jpg').exists():print('MISSING PHOTO',i,name,flush=True)
 except Exception as e: print('Photo unavailable',name,e)
 if os.environ.get('SPEECH_KEY') and os.environ.get('SPEECH_REGION'):
  try:
   ssml='<speak version="1.0" xml:lang="it-IT"><voice name="it-IT-ElsaNeural"><prosody rate="-8%">'+escape(name+'. '+desc)+'</prosody></voice></speak>'
   a=s.post('https://'+os.environ['SPEECH_REGION']+'.tts.speech.microsoft.com/cognitiveservices/v1',headers={'Ocp-Apim-Subscription-Key':os.environ['SPEECH_KEY'],'Content-Type':'application/ssml+xml','X-Microsoft-OutputFormat':'audio-24khz-48kbitrate-mono-mp3'},data=ssml.encode(),timeout=30);a.raise_for_status();(out/f'{i}.mp3').write_bytes(a.content)
  except Exception as e: print('Audio unavailable',name,type(e).__name__)
print('Photos:',len(list(out.glob('*.jpg'))),'MP3:',len(list(out.glob('*.mp3'))))
