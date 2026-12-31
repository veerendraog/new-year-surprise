const {db}=require('../db'),b=require('bcryptjs');
const [u,p]=[process.env.ADMIN_USER||process.argv[2],process.env.ADMIN_PASSWORD||process.argv[3]];
if(!u||!p||p.length<10){console.error('Usage: npm run create-admin -- <username> <password(min 10 chars)>');process.exit(1)}
db.prepare('INSERT INTO admins(username,hash) VALUES(?,?) ON CONFLICT(username) DO UPDATE SET hash=excluded.hash').run(u,b.hashSync(p,12));console.log('Admin saved:',u);
