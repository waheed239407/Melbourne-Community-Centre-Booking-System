'use strict'
const assert=require('node:assert/strict')
const fs=require('node:fs')
require('dotenv').config()
const {Pool}=require('pg')
const BASE=process.env.SMOKE_URL||'http://127.0.0.1:3001'
if(!/^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(BASE))throw Error('Use an isolated local test API')
if(process.env.TASK4_TEST_DATABASE!=='true'||process.env.NODE_ENV==='production'||process.env.SMTP_HOST||process.env.BOOKING_EMAIL_ENABLED==='true')throw Error('Use an isolated seeded database with email delivery disabled')
const pool=new Pool()
const results=[], benchmarks=[]
async function call(path,method='GET',body,token){
  const response=await fetch(BASE+path,{method,headers:{...(body?{'Content-Type':'application/json'}:{}),...(token?{Authorization:'Bearer '+token}:{})},...(body?{body:JSON.stringify(body)}:{}),signal:AbortSignal.timeout(15000)})
  return {status:response.status,data:await response.json().catch(()=>null)}
}
async function check(id,req,kind,scenario,expected,run){
  try{const actual=await run();results.push({id,req,kind,scenario,expected,actual,status:'Pass'});console.log('PASS '+id+': '+actual)}
  catch(error){results.push({id,req,kind,scenario,expected,actual:error.message,status:'Fail'});console.error('FAIL '+id+': '+error.message)}
}
function code(response,wanted){assert.equal(response.status,wanted);return 'HTTP '+response.status}
async function main(){
  const password=process.env.DEMO_PASSWORD
  const login=async email=>{const x=await call('/api/auth/login','POST',{email,password});assert.equal(x.status,200);return x.data}
  const community=await login('community.demo@mccbs.example'),staff=await login('staff.demo@mccbs.example')
  const rooms=(await call('/api/rooms')).data
  const room=rooms.find(r=>r.room_name==='Garden Studio')
  assert.ok(room)
  const start=new Date(Date.now()+120*86400000);start.setUTCHours(10,0,0,0)
  const end=new Date(start.getTime()+3600000)
  const body={roomId:room.room_id,attendees:5,purpose:'Task 4 integration evaluation',startTime:start.toISOString(),endTime:end.toISOString()}
  await check('X01','FR-01, FR-05','Security','Booking without token','HTTP 401',async()=>code(await call('/api/bookings','POST',body),401))
  await check('X02','FR-01, FR-08','Security','Forged bearer token','HTTP 401',async()=>code(await call('/api/staff/bookings','GET',undefined,'invalid.token.value'),401))
  await check('X03','FR-01','Invalid','Incorrect login password','HTTP 401',async()=>code(await call('/api/auth/login','POST',{email:community.user.email,password:password+'-incorrect'}),401))
  await check('X04','FR-05','Invalid','Attendees exceed room capacity','HTTP 400',async()=>code(await call('/api/bookings','POST',{...body,attendees:room.capacity+1},community.token),400))
  await check('X05','FR-05','Invalid','Reversed time range','HTTP 400',async()=>code(await call('/api/bookings','POST',{...body,startTime:body.endTime,endTime:body.startTime},community.token),400))
  await check('X06','FR-02, FR-03','Security','SQL-like input in capacity filter','HTTP 400',async()=>code(await call('/api/rooms?minCapacity='+encodeURIComponent("1 OR 1=1")),400))
  const b1=await call('/api/bookings','POST',body,community.token),b2=await call('/api/bookings','POST',body,community.token)
  assert.equal(b1.status,201);assert.equal(b2.status,201)
  const decision=id=>'/api/staff/bookings/'+id+'/decision'
  await check('X07','FR-08, FR-09','Security','Community token attempts staff decision','HTTP 403',async()=>code(await call(decision(b1.data.booking_id),'PATCH',{status:'APPROVED'},community.token),403))
  await check('X08','FR-06, FR-07','Security','Non-owner attempts cancellation','HTTP 404, booking unchanged',async()=>{
    const x=await call('/api/bookings/'+b1.data.booking_id+'/cancel','PATCH',undefined,staff.token);assert.equal(x.status,404)
    const q=await pool.query('SELECT status FROM bookings WHERE booking_id=$1',[b1.data.booking_id]);assert.equal(q.rows[0].status,'PENDING');return 'HTTP 404, status PENDING'
  })
  await check('X09','FR-04, FR-09','Integrity','Simultaneous approval of overlapping requests','One HTTP 200, one HTTP 409, one approved row',async()=>{
    const responses=await Promise.all([b1,b2].map(b=>call(decision(b.data.booking_id),'PATCH',{status:'APPROVED'},staff.token)))
    assert.deepEqual(responses.map(r=>r.status).sort(),[200,409])
    const q=await pool.query('SELECT COUNT(*)::int AS count FROM bookings WHERE booking_id=ANY($1::uuid[]) AND status=$2',[[b1.data.booking_id,b2.data.booking_id],'APPROVED'])
    assert.equal(q.rows[0].count,1);return 'HTTP 200 and 409, one approved row'
  })
  await check('X10','FR-05, FR-11','Integrity','Booking audit and notification records persist','Two request audit rows and two queued notices',async()=>{
    const ids=[b1.data.booking_id,b2.data.booking_id]
    const a=await pool.query("SELECT COUNT(*)::int AS n FROM audit_logs WHERE entity_id=ANY($1::text[]) AND action='REQUESTED'",[ids])
    const n=await pool.query("SELECT COUNT(*)::int AS n FROM notifications WHERE booking_id=ANY($1::uuid[]) AND notification_type='REQUEST_RECEIVED' AND delivery_status='QUEUED'",[ids])
    assert.equal(a.rows[0].n,2);assert.equal(n.rows[0].n,2);return '2 audit records and 2 queued notices'
  })
  await check('X11','FR-04, FR-09','Integrity','Direct database overlap constraint','PostgreSQL 23P01',async()=>{
    const approved=await pool.query("SELECT * FROM bookings WHERE booking_id=ANY($1::uuid[]) AND status='APPROVED'",[[b1.data.booking_id,b2.data.booking_id]])
    const b=approved.rows[0];assert.ok(b)
    await assert.rejects(pool.query("INSERT INTO bookings(user_id,room_id,purpose,start_time,end_time,status,decided_by,decided_at,attendees) VALUES($1,$2,$3,$4,$5,'APPROVED',$6,NOW(),1)",[b.user_id,b.room_id,'Constraint check',b.start_time,b.end_time,staff.user.user_id]),e=>e.code==='23P01')
    return 'PostgreSQL 23P01'
  })
  for(const b of [b1,b2])await call('/api/bookings/'+b.data.booking_id+'/cancel','PATCH',undefined,community.token)
  const targets=[['/api/rooms?minCapacity=10',undefined],['/api/promotions',undefined],['/api/bookings/mine',community.token],['/api/staff/summary',staff.token]]
  for(const [name,concurrency,count] of [['Normal mixed reads',1,40],['Peak mixed reads',100,100]]){
    const durations=[];let success=0;let next=0;const t=performance.now()
    await Promise.all(Array.from({length:concurrency},async()=>{
      while(next<count){const i=next++;const [path,token]=targets[i%targets.length];const before=performance.now()
        try{const x=await call(path,'GET',undefined,token);if(x.status===200&&x.data!==null)success++}catch(_){}finally{durations.push(performance.now()-before)}
      }
    }))
    const elapsed=performance.now()-t;durations.sort((a,b)=>a-b)
    const quant=p=>Math.round(durations[Math.ceil(p*durations.length)-1]*100)/100
    const record={name,concurrency,count,success,p50:quant(.5),p95:quant(.95),max:quant(1),elapsed:Math.round(elapsed),rps:Math.round(count/(elapsed/1000)*10)/10,status:success===count?'Pass':'Fail'}
    benchmarks.push(record);console.log('TASK4 BENCHMARK '+JSON.stringify(record))
  }
}
main().catch(error=>{console.error(error.message);process.exitCode=1}).finally(async()=>{
  fs.writeFileSync(process.env.TASK4_RESULTS||'task4-results.json',JSON.stringify({results,benchmarks},null,2))
  await pool.end()
  if(results.some(r=>r.status==='Fail')||benchmarks.some(r=>r.status==='Fail')||results.length!==11||benchmarks.length!==2)process.exitCode=1
})
