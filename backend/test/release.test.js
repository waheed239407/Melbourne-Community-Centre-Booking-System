'use strict'
const test=require('node:test')
const assert=require('node:assert/strict')
const {csvCell,bookingCsv,sendNextNotice}=require('../lib/release')

test('CSV escapes delimiters, quotes and spreadsheet formulas',()=>{
  assert.equal(csvCell('Room, "A"'),'"Room, ""A"""')
  assert.equal(csvCell(' =SUM(1,2)'),'"\' =SUM(1,2)"')
  assert.equal(csvCell('@command'),'"\'@command"')
})
test('Booking CSV excludes contact information and uses ISO dates',()=>{
  const csv=bookingCsv([{booking_id:'booking-1',room_name:'Banksia Room',centre_name:'South Melbourne',status:'APPROVED',
    start_time:new Date('2027-01-01T10:00:00Z'),end_time:new Date('2027-01-01T11:00:00Z'),attendees:10,email:'private@example.com'}])
  assert.match(csv,/booking_id,centre_name,room_name,status,start_time,end_time,attendees/)
  assert.match(csv,/2027-01-01T10:00:00.000Z/)
  assert.doesNotMatch(csv,/private@example.com/)
})
function fakePool(row){
  const calls=[]
  const client={async query(sql,params){calls.push({sql,params});return sql.includes('SELECT n.notification_id')?{rowCount:row?1:0,rows:row?[row]:[]}:{rowCount:1,rows:[]}},release(){calls.push({sql:'RELEASE'})}}
  return {pool:{async connect(){return client}},calls}
}
const notice={notification_id:1,notification_type:'APPROVED',booking_id:'booking-1',email:'test@example.com',room_name:'Banksia Room',start_time:'2027-01-01T10:00:00Z',end_time:'2027-01-01T11:00:00Z'}
test('Successful notification transport records SENT',async()=>{
  const {pool,calls}=fakePool(notice)
  const sent=[]
  assert.equal(await sendNextNotice(pool,{async sendMail(message){sent.push(message)}},'sender@example.com'),true)
  assert.equal(sent[0].to,notice.email)
  assert.match(sent[0].subject,/approved/)
  assert.deepEqual(calls.find(x=>x.sql.includes('UPDATE notifications')).params,[1,'SENT'])
  assert.equal(calls.at(-1).sql,'RELEASE')
})
test('Failed notification transport records FAILED',async()=>{
  const {pool,calls}=fakePool(notice)
  await sendNextNotice(pool,{async sendMail(){throw Error('SMTP unavailable')}},'sender@example.com')
  assert.deepEqual(calls.find(x=>x.sql.includes('UPDATE notifications')).params,[1,'FAILED'])
})
test('Empty queue does not send email',async()=>{
  const {pool,calls}=fakePool(null)
  assert.equal(await sendNextNotice(pool,{async sendMail(){assert.fail('No message expected')}},'sender@example.com'),false)
  assert.equal(calls.some(x=>x.sql.includes('UPDATE notifications')),false)
})
