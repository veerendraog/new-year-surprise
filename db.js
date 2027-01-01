const Database=require('better-sqlite3'),fs=require('fs'),path=require('path');
const DATA=path.resolve(process.env.DATA_DIR||'./data');fs.mkdirSync(path.join(DATA,'uploads'),{recursive:true});
const db=new Database(path.join(DATA,'app.db'));db.pragma('journal_mode=WAL');
db.exec(`CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY,username TEXT UNIQUE,hash TEXT);
CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY CHECK(id=1),json TEXT,updated TEXT);
CREATE TABLE IF NOT EXISTS uploads(id INTEGER PRIMARY KEY,file TEXT,kind TEXT,caption TEXT,created TEXT)`);
const T={romantic:{bg1:'#ffe3ee',bg2:'#ffb6d0',text:'#7a1f4a',btn:'#ff5c9a',glow:'#ff8fba'},
black:{bg1:'#0b0b0b',bg2:'#241a05',text:'#f5d77a',btn:'#d4a017',glow:'#ffd34d'},
purple:{bg1:'#efe1ff',bg2:'#b79cf2',text:'#3f1f7a',btn:'#8a55e8',glow:'#c9a8ff'},
rose:{bg1:'#ffd6d6',bg2:'#e0365a',text:'#5c0a1f',btn:'#c4143c',glow:'#ff6f8e'},
white:{bg1:'#ffffff',bg2:'#fff3d6',text:'#6b5415',btn:'#c9a227',glow:'#f3d77a'}};
const defaults=()=>({enabled:true,title:'Happy New Year 2027 Surprise ❤️',description:'A little surprise for you',publicUrl:'',recipient:'Naveena',sender:'veerendra',
texts:{welcomeTitle:'Hey {name}! ❤️',welcomeSub:'Someone special has a little surprise for you...',openBtn:'Open Your Surprise 💌',revealTitle:'HAPPY NEW YEAR 2027, {name}! ❤️',finalText:'{name}, you make this year a little more special. ❤️',replayBtn:'Replay 🔁',shareBtn:'Share 💌'},
messages:[{text:"Dear {name}, ❤️\n\nHappy New Year 2027!\n\nAs we step into this new year, I just want to wish you endless happiness, beautiful memories and countless reasons to smile.\n\nI hope this year brings you closer to all your dreams. No matter how busy life gets, never forget how special you are.\n\nThank you for being a beautiful part of my life. I hope we create many more unforgettable memories together.\n\nKeep smiling, stay happy and always be yourself.\n\nWishing you a magical 2027! ❤️\n\nWith lots of wishes,\n— {sender}",align:'left'}],
theme:{preset:'romantic',...T.romantic,font:'Dancing Script, cursive',radius:18,glow:T.romantic.glow},
anim:{hearts:true,petals:true,fireworks:true,confetti:true,sparkles:true,envelope:true,reveal:true,particles:true,transitions:true,speed:1,density:1},
music:{enabled:false,url:'',title:'',volume:0.6},images:[],bg:{url:'',opacity:1,blur:0,brightness:1,position:'center',size:'cover'},
btn:{variant:'romantic',color:'',textColor:'',size:1.3,radius:18,shadow:true,hover:'lift'},
gallery:[],
video:{enabled:false,url:'',title:'A special video message'},
countdown:{enabled:false,date:'',doneText:'🎆 Happy New Year! 🎆'},
secretReveal:{enabled:false,password:'',message:'You are truly special ❤️'},
effects:{galaxy:true,floatingStars:true,customCursor:true,interactive:true},
photoReveal:{enabled:false,image:'',title:'A special memory ❤️'}
});

const get=()=>{const r=db.prepare('SELECT json FROM settings WHERE id=1').get();return r?{...defaults(),...JSON.parse(r.json)}:defaults()};
const save=s=>db.prepare("INSERT INTO settings(id,json,updated) VALUES(1,?,?) ON CONFLICT(id) DO UPDATE SET json=excluded.json,updated=excluded.updated").run(JSON.stringify(s),new Date().toISOString());
const updated=()=>(db.prepare('SELECT updated FROM settings WHERE id=1').get()||{}).updated||null;
module.exports={db,DATA,get,save,defaults,updated,T};
