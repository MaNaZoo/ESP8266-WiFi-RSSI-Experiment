import os, time, tkinter as tk, statistics as st, collections
import serial
root=tk.Tk(); root.title('ESP8266 | Ensayo de intensidad Wi-Fi (RSSI)');root.geometry('850x550');root.configure(bg='#142333')
bar=tk.Frame(root,bg='#142333');bar.pack(fill='x',padx=15,pady=15)
tk.Label(bar,text='Red autorizada (2,4 GHz):',bg='#142333',fg='white').pack(side='left')
ssid=tk.Entry(bar,width=24);ssid.pack(side='left',padx=8)
state=tk.StringVar(value='Pulsa Iniciar. Solo mide intensidad de la red seleccionada.')
tk.Label(root,textvariable=state,bg='#142333',fg='white',font=('Segoe UI',13),wraplength=800).pack(pady=10)
canvas=tk.Canvas(root,bg='#0c1723',height=350,highlightthickness=0);canvas.pack(fill='both',expand=True,padx=15,pady=8)
values=collections.deque(maxlen=180); baseline=[]; calibration=None; port=None; pending=0; last_ping=0; running=False; bu=b''; consecutive=0; missed=0
def stop():
 global port,running
 running=False
 if port:
  try:port.write(b'STOP\n');port.close()
  except Exception:pass
 port=None;state.set('Medicion detenida.')
def start():
 global port,pending,running,bu,missed
 if running:stop()
 name=ssid.get().strip().encode()
 if not (1<=len(name)<=32):state.set('SSID invalido');return
 try:
  port=serial.Serial();port.port=os.getenv('RSSI_PORT','COM5');port.baudrate=115200;port.timeout=0;port.dtr=False;port.rts=False;port.open()
 except Exception as e:state.set('No se pudo abrir el puerto serie: '+str(e));return
 values.clear();baseline.clear();reset();bu=b'';running=True;missed=0
 pending=time.monotonic()+2
 state.set('Buscando la red seleccionada en 2,4 GHz...')
def reset():
 global calibration,consecutive
 baseline.clear();calibration=None;consecutive=0
 state.set('Calibrando: mantente quieto durante 30 lecturas validas.')
def draw():
 canvas.delete('all');w=max(canvas.winfo_width(),200);h=max(canvas.winfo_height(),120)
 for db in range(-100,-19,10):
  y=15+(-20-db)/80*(h-35);canvas.create_line(52,y,w-12,y,fill='#293c4d');canvas.create_text(28,y,text=str(db),fill='#9fb3c5')
 if calibration:
  level,limit=calibration
  for v in (level-limit,level+limit):
   y=15+(-20-v)/80*(h-35);canvas.create_line(52,y,w-12,y,fill='#f1b951',dash=(5,4))
 pts=[]
 for i,v in enumerate(values):
  x=52+i/179*(w-64);y=15+(-20-max(-100,min(-20,v)))/80*(h-35);pts.extend((x,y))
 if len(pts)>=4:canvas.create_line(*pts,fill='#59d7c7',width=2)
 canvas.create_text(w-20,h-12,anchor='e',text='Ultimas 180 lecturas | dBm',fill='#9fb3c5')
def tick():
 global port,pending,bu,calibration,consecutive,missed,last_ping
 if running and port:
  try:
   if pending and time.monotonic()>pending:
    port.write(b'SET:'+ssid.get().strip().encode()+b'\n');pending=0; last_ping=time.monotonic()
   if not pending and time.monotonic()-last_ping>2:
    port.write(b'PING\n');last_ping=time.monotonic()
   bu+=port.read(port.in_waiting or 1)
   while b'\n' in bu:
    raw,bu=bu.split(b'\n',1); s=raw.decode('ascii','ignore').strip()
    if s=='MISS':
     missed+=1
     if missed>=3:state.set('Sin mediciones: verifica que tu red tambien emita en 2,4 GHz.')
    if s.startswith('RSSI,'):
     _,_,r,ch=s.split(',');v=int(r);values.append(v);missed=0
     if calibration is None:
      baseline.append(v);state.set(f'Calibrando {len(baseline)}/30: {v} dBm | canal {ch}')
      if len(baseline)>=30:
       med=st.median(baseline);mad=st.median(abs(x-med) for x in baseline);calibration=(med,max(3.0,4*1.4826*mad))
     else:
      med,lim=calibration;consecutive=consecutive+1 if abs(v-med)>lim else 0
      label='PERTURBACION RF (posible movimiento)' if consecutive>=3 else 'Nivel estable / sin cambio sostenido'
      state.set(f'{label} | {v} dBm | canal {ch} | umbral +/-{lim:.1f} dB')
  except Exception as e:
   stop();state.set('Error: '+str(e))
 draw();root.after(150,tick)
tk.Button(bar,text='Iniciar',command=start).pack(side='left',padx=5)
tk.Button(bar,text='Recalibrar',command=reset).pack(side='left')
tk.Button(bar,text='Detener',command=stop).pack(side='left',padx=5)
tk.Label(root,text='Solo para prueba controlada con participantes informados. RSSI no identifica personas ni confirma movimiento.',bg='#142333',fg='#9fb3c5',wraplength=800).pack(pady=8)
root.protocol('WM_DELETE_WINDOW',lambda:(stop(),root.destroy()));root.after(150,tick);root.mainloop()
