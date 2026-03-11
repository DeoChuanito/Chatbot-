const chat=document.getElementById('chat');
const form=document.getElementById('chatForm');
const msg=document.getElementById('msg');
const sttBtn=document.getElementById('sttBtn');
const ttsBtn=document.getElementById('ttsBtn');
const clearBtn=document.getElementById('clearBtn');
const bookBtn=document.getElementById('bookBtn');
const loadApptBtn=document.getElementById('loadApptBtn');
const apptList=document.getElementById('apptList');
const avatarWrap=document.getElementById('avatarWrap');
const themeBtn=document.getElementById('themeBtn');
let ttsEnabled=true;
let talkTimer=null;

function addBubble(text,who='bot',cls=''){const d=document.createElement('div');d.className=`bubble ${who} ${cls}`;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d;}
function setTalking(on){avatarWrap.classList.toggle('talking',on)}
function pickBestVoice(){const voices=window.speechSynthesis?speechSynthesis.getVoices():[];return voices.find(v=>/andika/i.test(v.name))||voices.find(v=>/id[-_ ]?id|indonesia/i.test(v.lang+' '+v.name))||voices[0]||null}

async function speak(text){if(!ttsEnabled)return;setTalking(true);if(talkTimer)clearInterval(talkTimer);talkTimer=setInterval(()=>setTalking(true),120);try{const res=await fetch('/tts',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});const data=await res.json();if(data.audioBase64){const audio=new Audio(`data:audio/mp3;base64,${data.audioBase64}`);audio.onended=()=>{clearInterval(talkTimer);setTalking(false)};await audio.play();return;}}catch{}
if(window.speechSynthesis){const u=new SpeechSynthesisUtterance(text);u.lang='id-ID';const v=pickBestVoice();if(v)u.voice=v;u.rate=0.96;u.pitch=1.02;u.onend=()=>{clearInterval(talkTimer);setTalking(false)};speechSynthesis.cancel();speechSynthesis.speak(u);}else{clearInterval(talkTimer);setTalking(false)}}
window.speechSynthesis&&speechSynthesis.onvoiceschanged&&(speechSynthesis.onvoiceschanged=()=>{});

async function askBot(question){const typing=addBubble('Xavier lagi mikir...','bot','typing');try{const res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});const data=await res.json();typing.remove();addBubble(data.answer||'Maaf, belum ada jawaban.','bot');speak(data.answer||'');}catch{typing.remove();addBubble('Server error, cek backend ya bro.','bot');}}

async function refreshAppointments(){
  try{
    const res=await fetch('/appointments');
    const rows=await res.json();
    const active = rows.filter(r => (r.status || '').toLowerCase() !== 'cancelled');
    apptList.innerHTML='';
    if(!active.length){apptList.innerHTML='<div class="appt-item meta">Belum ada booking aktif.</div>';return;}
    active.forEach(r=>{
      const d=document.createElement('div');
      d.className='appt-item';
      d.innerHTML=`<div><b>#${r.id}</b> ${r.patient_name} • ${r.doctor_name}</div>
      <div class="meta">${r.facility_name} | ${r.date} ${r.time} | status: ${r.status}</div>
      <div class="row">
        <input type="datetime-local" id="res-${r.id}" />
        <div>
          <button class="btn ghost" onclick="rescheduleAppt(${r.id})">Reschedule</button>
          <button class="btn ghost" onclick="cancelAppt(${r.id})">Cancel</button>
        </div>
      </div>`;
      apptList.appendChild(d);
    });
  }catch{apptList.innerHTML='<div class="appt-item meta">Gagal load booking.</div>'}
}

window.cancelAppt=async(id)=>{
  await fetch(`/appointments/${id}`,{method:'DELETE'});
  addBubble(`Appointment #${id} dibatalkan.`, 'bot');
  refreshAppointments();
}

window.rescheduleAppt=async(id)=>{
  const v=document.getElementById(`res-${id}`).value;
  if(!v){addBubble('Pilih tanggal & jam dulu ya bro.', 'bot');return;}
  const [date,time]=v.split('T');
  await fetch(`/appointments/${id}`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({date,time})});
  addBubble(`Appointment #${id} direschedule ke ${date} ${time}.`, 'bot');
  refreshAppointments();
}

form.addEventListener('submit',async(e)=>{e.preventDefault();const q=msg.value.trim();if(!q)return;addBubble(q,'me');msg.value='';await askBot(q);});
ttsBtn.addEventListener('click',()=>{ttsEnabled=!ttsEnabled;ttsBtn.textContent=ttsEnabled?'🔊 TTS ON':'🔇 TTS OFF';});
clearBtn.addEventListener('click',()=>{chat.innerHTML='';addBubble('Chat dibersihkan. Kita mulai lagi bro 😎','bot');});
loadApptBtn.addEventListener('click',refreshAppointments);
sttBtn.addEventListener('click',()=>{const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert('Browser belum support STT Web Speech API');return;}const rec=new SR();rec.lang='id-ID';rec.interimResults=false;rec.onresult=(e)=>{msg.value=e.results[0][0].transcript;};rec.start();});

bookBtn.addEventListener('click',async()=>{const body={patient_name:document.getElementById('pName').value.trim(),doctor_name:document.getElementById('dName').value.trim(),facility_name:document.getElementById('fName').value.trim(),date:document.getElementById('aDate').value,time:document.getElementById('aTime').value,notes:document.getElementById('aNotes').value.trim()||null};if(!body.patient_name||!body.doctor_name||!body.facility_name||!body.date||!body.time){addBubble('Isi dulu form appointment yang wajib ya bro.','bot');return;}try{const res=await fetch('/appointments',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const data=await res.json();addBubble(`Booking sukses ✅ ID ${data.id} | ${body.patient_name} - ${body.doctor_name} (${body.date} ${body.time})`,'bot');refreshAppointments();}catch{addBubble('Gagal booking, coba lagi bentar.','bot');}});

themeBtn.addEventListener('click',()=>{const b=document.body;const dark=b.getAttribute('data-theme')!=='light';b.setAttribute('data-theme',dark?'light':'dark');themeBtn.textContent=dark?'☀️ Light':'🌙 Dark';});

addBubble('Halo bro! Aku Xavier. Tanya BPJS atau bikin appointment langsung di sini 😎','bot');
refreshAppointments();